"""Frame, fence and conversion checks."""

from __future__ import annotations

import pytest

from swarm_core.frames import Geofence, GeoOrigin, GeoPoint, LocalPoint, geo_to_local, local_to_geo


def test_local_geo_round_trip() -> None:
    origin = GeoOrigin(39.9250, 32.8369)
    point = LocalPoint(1234.5, -678.9, 120.0)
    geo = local_to_geo(point, origin)
    assert isinstance(geo, GeoPoint)
    back = geo_to_local(geo, origin)
    assert back.x_m == pytest.approx(point.x_m, abs=1e-6)
    assert back.y_m == pytest.approx(point.y_m, abs=1e-6)
    assert back.z_m == pytest.approx(point.z_m)


def test_geofence_contains() -> None:
    fence = Geofence(center=LocalPoint(0.0, 0.0), radius_m=100.0)
    assert fence.contains(LocalPoint(99.0, 0.0)) is True
    assert fence.contains(LocalPoint(101.0, 0.0)) is False


def test_geofence_requires_positive_radius() -> None:
    with pytest.raises(ValueError):
        Geofence(center=LocalPoint(0.0, 0.0), radius_m=0.0)


def test_local_frame_is_fixed() -> None:
    with pytest.raises(ValueError):
        LocalPoint(0.0, 0.0, frame="WGS84")


def test_non_finite_rejected() -> None:
    with pytest.raises(ValueError):
        LocalPoint(float("nan"), 0.0)
