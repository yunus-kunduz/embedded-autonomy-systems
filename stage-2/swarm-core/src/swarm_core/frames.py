"""Shared local navigation frame for the Stage 2 swarm.

Project 01 navigates in WGS-84 latitude/longitude, while Projects 02 and 03 use
a local metric frame. The swarm contract fixes one frame (``LOCAL_NED``) and
provides a deterministic tangent-plane conversion so every member computes the
same coordinates for the same point.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

M_PER_DEG_LAT = 111320.0
LOCAL_FRAME = "LOCAL_NED"


def _number(value: object, label: str) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    raise ValueError(f"{label} must be numeric")


def _finite(value: float, label: str) -> float:
    if not math.isfinite(value):
        raise ValueError(f"{label} must be finite")
    return float(value)


@dataclass(frozen=True)
class GeoOrigin:
    """WGS-84 tangent-plane origin shared by every swarm member."""

    lat_deg: float
    lon_deg: float

    def __post_init__(self) -> None:
        _finite(self.lat_deg, "origin latitude")
        _finite(self.lon_deg, "origin longitude")
        if not -90.0 <= self.lat_deg <= 90.0:
            raise ValueError("origin latitude out of range")
        if not -180.0 <= self.lon_deg <= 180.0:
            raise ValueError("origin longitude out of range")


@dataclass(frozen=True)
class GeoPoint:
    """WGS-84 point with altitude above the shared origin."""

    lat_deg: float
    lon_deg: float
    alt_m: float = 0.0

    def __post_init__(self) -> None:
        _finite(self.lat_deg, "latitude")
        _finite(self.lon_deg, "longitude")
        _finite(self.alt_m, "altitude")
        if not -90.0 <= self.lat_deg <= 90.0:
            raise ValueError("latitude out of range")
        if not -180.0 <= self.lon_deg <= 180.0:
            raise ValueError("longitude out of range")


@dataclass(frozen=True)
class LocalPoint:
    """Metric point in the shared local frame (x east, y north, z up)."""

    x_m: float
    y_m: float
    z_m: float = 0.0
    frame: str = LOCAL_FRAME

    def __post_init__(self) -> None:
        _finite(self.x_m, "x")
        _finite(self.y_m, "y")
        _finite(self.z_m, "z")
        if self.frame != LOCAL_FRAME:
            raise ValueError(
                f"unsupported frame {self.frame!r}; the swarm contract fixes {LOCAL_FRAME}"
            )

    def as_dict(self) -> dict[str, float | str]:
        return {"frame": self.frame, "x_m": self.x_m, "y_m": self.y_m, "z_m": self.z_m}

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> LocalPoint:
        return cls(
            x_m=_number(data["x_m"], "x_m"),
            y_m=_number(data["y_m"], "y_m"),
            z_m=_number(data.get("z_m", 0.0), "z_m"),
            frame=str(data.get("frame", LOCAL_FRAME)),
        )


def local_to_geo(point: LocalPoint, origin: GeoOrigin) -> GeoPoint:
    """Convert a local metric point to WGS-84 using the shared origin."""

    lat = origin.lat_deg + point.y_m / M_PER_DEG_LAT
    lon = origin.lon_deg + point.x_m / (M_PER_DEG_LAT * math.cos(math.radians(origin.lat_deg)))
    return GeoPoint(lat, lon, point.z_m)


def geo_to_local(point: GeoPoint, origin: GeoOrigin) -> LocalPoint:
    """Convert a WGS-84 point to the shared local metric frame."""

    north = (point.lat_deg - origin.lat_deg) * M_PER_DEG_LAT
    east = (point.lon_deg - origin.lon_deg) * M_PER_DEG_LAT * math.cos(math.radians(origin.lat_deg))
    return LocalPoint(east, north, point.alt_m)


def horizontal_distance(a: LocalPoint, b: LocalPoint) -> float:
    return math.hypot(a.x_m - b.x_m, a.y_m - b.y_m)


def bearing_deg(a: LocalPoint, b: LocalPoint) -> float:
    """Compass bearing from a to b (0 = north, clockwise)."""

    angle = math.degrees(math.atan2(b.x_m - a.x_m, b.y_m - a.y_m))
    return (angle + 360.0) % 360.0


@dataclass(frozen=True)
class Geofence:
    """Circular operating fence in the shared local frame."""

    center: LocalPoint
    radius_m: float

    def __post_init__(self) -> None:
        if not math.isfinite(self.radius_m) or self.radius_m <= 0:
            raise ValueError("geofence radius must be positive and finite")

    def contains(self, point: LocalPoint) -> bool:
        return horizontal_distance(self.center, point) <= self.radius_m
