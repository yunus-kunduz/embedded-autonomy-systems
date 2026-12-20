#!/usr/bin/env python3
"""CAD-as-code generator for Project 03 P3 airframe and payload reference parts.

Dependency-free (Python 3.10-3.12 standard library). Prismatic parts are built
by extruding 2D outlines with holes using an ear-clipping triangulator and are
written as binary STL plus a manifest entry with geometry, mass, mesh-integrity
and manufacturing metadata.

This is a pure-Python CAD kernel substitute, not SolidWorks/AutoCAD/OpenSCAD.
It is the authoritative reference CAD source for the P3 host baseline; the
generated STLs are reproducible reference artefacts and are NOT RELEASED FOR
PRODUCTION.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import struct
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence

GENERATOR_VERSION = "1.0.0"
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MECH_DIR = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT_DIR = MECH_DIR / "exports"
PARAMETERS_PATH = MECH_DIR / "data" / "design_parameters.json"

Point = tuple[float, float]
Point3 = tuple[float, float, float]
Triangle = tuple[Point3, Point3, Point3]


def _polygon_area(poly: Sequence[Point]) -> float:
    total = 0.0
    count = len(poly)
    for index in range(count):
        x1, y1 = poly[index]
        x2, y2 = poly[(index + 1) % count]
        total += x1 * y2 - x2 * y1
    return total / 2.0


def _cross(a: Point, b: Point, c: Point) -> float:
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _point_in_polygon(point: Point, poly: Sequence[Point]) -> bool:
    x, y = point
    inside = False
    count = len(poly)
    for index in range(count):
        x1, y1 = poly[index]
        x2, y2 = poly[(index + 1) % count]
        if (
            abs(_cross((x1, y1), (x2, y2), point)) < 1e-9
            and min(x1, x2) - 1e-9 <= x <= max(x1, x2) + 1e-9
            and min(y1, y2) - 1e-9 <= y <= max(y1, y2) + 1e-9
        ):
            return True
        if (y1 > y) != (y2 > y):
            x_intersection = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if x_intersection > x:
                inside = not inside
    return inside


def _segments_intersect(a: Point, b: Point, c: Point, d: Point) -> bool:
    def orient(p: Point, q: Point, r: Point) -> int:
        value = _cross(p, q, r)
        if value > 1e-9:
            return 1
        if value < -1e-9:
            return -1
        return 0

    def on_segment(p: Point, q: Point, r: Point) -> bool:
        return (
            min(p[0], q[0]) - 1e-9 <= r[0] <= max(p[0], q[0]) + 1e-9
            and min(p[1], q[1]) - 1e-9 <= r[1] <= max(p[1], q[1]) + 1e-9
            and abs(_cross(p, q, r)) < 1e-9
        )

    o1 = orient(a, b, c)
    o2 = orient(a, b, d)
    o3 = orient(c, d, a)
    o4 = orient(c, d, b)
    if o1 != o2 and o3 != o4 and o1 * o2 < 0 and o3 * o4 < 0:
        return True
    if o1 == 0 and on_segment(a, b, c):
        return True
    if o2 == 0 and on_segment(a, b, d):
        return True
    if o3 == 0 and on_segment(c, d, a):
        return True
    if o4 == 0 and on_segment(c, d, b):
        return True
    return False


def _bridge_holes(outer: list[Point], holes: list[list[Point]]) -> list[Point]:
    poly = list(outer)
    remaining = [list(hole) for hole in holes]
    remaining.sort(key=lambda hole: -max(point[0] for point in hole))
    for hole in remaining:
        best: tuple[float, int, int] | None = None
        outer_edges = [(poly[index], poly[(index + 1) % len(poly)]) for index in range(len(poly))]
        other_holes = [item for item in remaining if item is not hole]
        for i, a in enumerate(poly):
            for j, b in enumerate(hole):
                ok = True
                for c, d in outer_edges:
                    if c == a or d == a:
                        continue
                    if _segments_intersect(a, b, c, d):
                        ok = False
                        break
                if not ok:
                    continue
                for other in other_holes:
                    for k in range(len(other)):
                        if _segments_intersect(a, b, other[k], other[(k + 1) % len(other)]):
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    continue
                for t in (0.25, 0.5, 0.75):
                    point = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
                    if not _point_in_polygon(point, outer):
                        ok = False
                        break
                    for candidate in [hole] + other_holes:
                        if _point_in_polygon(point, candidate) and not any(
                            abs(point[0] - vertex[0]) < 1e-9 and abs(point[1] - vertex[1]) < 1e-9
                            for vertex in candidate
                        ):
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    continue
                distance = (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2
                if best is None or distance < best[0]:
                    best = (distance, i, j)
        if best is None:
            raise ValueError("Unable to find a non-crossing bridge for hole")
        _, i, j = best
        rotated = hole[j:] + hole[:j]
        poly = poly[: i + 1] + rotated + [rotated[0]] + poly[i:]
        remaining = [item for item in remaining if item is not hole]
    return poly


def _ear_clip(poly: Sequence[Point]) -> list[tuple[Point, Point, Point]]:
    cleaned: list[Point] = []
    for point in poly:
        if not cleaned or (
            abs(point[0] - cleaned[-1][0]) > 1e-9 or abs(point[1] - cleaned[-1][1]) > 1e-9
        ):
            cleaned.append(point)
    if (
        len(cleaned) > 1
        and abs(cleaned[0][0] - cleaned[-1][0]) < 1e-9
        and abs(cleaned[0][1] - cleaned[-1][1]) < 1e-9
    ):
        cleaned.pop()
    points = cleaned
    if _polygon_area(points) < 0:
        points = list(reversed(points))
    triangles: list[tuple[Point, Point, Point]] = []
    guard = 0
    while len(points) > 3 and guard < 10000:
        guard += 1
        found = False
        count = len(points)
        for i in range(count):
            a = points[(i - 1) % count]
            b = points[i]
            c = points[(i + 1) % count]
            if _cross(a, b, c) <= 1e-9:
                continue
            blocked = False
            for p in points:
                if p in (a, b, c):
                    continue
                if (
                    abs(p[0] - a[0]) < 1e-9
                    and abs(p[1] - a[1]) < 1e-9
                    or abs(p[0] - b[0]) < 1e-9
                    and abs(p[1] - b[1]) < 1e-9
                    or abs(p[0] - c[0]) < 1e-9
                    and abs(p[1] - c[1]) < 1e-9
                ):
                    continue
                c1 = _cross(a, b, p)
                c2 = _cross(b, c, p)
                c3 = _cross(c, a, p)
                if c1 >= -1e-9 and c2 >= -1e-9 and c3 >= -1e-9:
                    blocked = True
                    break
            if blocked:
                continue
            triangles.append((a, b, c))
            points.pop(i)
            found = True
            break
        if not found:
            removed = False
            for i in range(len(points)):
                a = points[(i - 1) % len(points)]
                b = points[i]
                c = points[(i + 1) % len(points)]
                if (
                    abs(_cross(a, b, c)) < 1e-9
                    and min(a[0], c[0]) - 1e-9 <= b[0] <= max(a[0], c[0]) + 1e-9
                    and min(a[1], c[1]) - 1e-9 <= b[1] <= max(a[1], c[1]) + 1e-9
                ):
                    points.pop(i)
                    removed = True
                    break
            if not removed:
                raise ValueError(f"Ear clipping stuck with {len(points)} vertices")
    if len(points) == 3:
        triangles.append((points[0], points[1], points[2]))
    if len(points) > 3:
        raise ValueError("Ear clipping produced no final triangle")
    return triangles


def circle(
    cx: float, cy: float, radius: float, segments: int = 24, ccw: bool = False
) -> list[Point]:
    points = [
        (
            cx + radius * math.cos(2.0 * math.pi * k / segments),
            cy + radius * math.sin(2.0 * math.pi * k / segments),
        )
        for k in range(segments)
    ]
    return points if ccw else list(reversed(points))


def rounded_rect(
    width: float,
    height: float,
    radius: float,
    cx: float = 0.0,
    cy: float = 0.0,
    segments_per_corner: int = 5,
) -> list[Point]:
    if radius <= 0 or radius * 2 > min(width, height):
        raise ValueError("Invalid rounded rectangle radius")
    hw = width / 2.0
    hh = height / 2.0
    centers = [
        (cx + hw - radius, cy - hh + radius, -90.0, 0.0),
        (cx + hw - radius, cy + hh - radius, 0.0, 90.0),
        (cx - hw + radius, cy + hh - radius, 90.0, 180.0),
        (cx - hw + radius, cy - hh + radius, 180.0, 270.0),
    ]
    points: list[Point] = []
    for ox, oy, start, end in centers:
        for step in range(segments_per_corner + 1):
            angle = math.radians(start + (end - start) * step / segments_per_corner)
            points.append((ox + radius * math.cos(angle), oy + radius * math.sin(angle)))
    # Remove duplicate corner points where arcs meet straight edges.
    cleaned: list[Point] = []
    for point in points:
        if not cleaned or (
            abs(point[0] - cleaned[-1][0]) > 1e-9 or abs(point[1] - cleaned[-1][1]) > 1e-9
        ):
            cleaned.append(point)
    if abs(cleaned[0][0] - cleaned[-1][0]) < 1e-9 and abs(cleaned[0][1] - cleaned[-1][1]) < 1e-9:
        cleaned.pop()
    return cleaned


def slot(
    cx: float,
    cy: float,
    total_length: float,
    width: float,
    segments: int = 8,
    ccw: bool = False,
) -> list[Point]:
    if total_length <= width:
        return circle(cx, cy, width / 2.0, max(segments * 2, 12), ccw=ccw)
    radius = width / 2.0
    half_straight = (total_length - width) / 2.0
    points: list[Point] = []
    right_cx = cx + half_straight
    for step in range(segments + 1):
        angle = math.radians(-90.0 + 180.0 * step / segments)
        points.append((right_cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    left_cx = cx - half_straight
    for step in range(segments + 1):
        angle = math.radians(90.0 + 180.0 * step / segments)
        points.append((left_cx + radius * math.cos(angle), cy + radius * math.sin(angle)))
    cleaned: list[Point] = []
    for point in points:
        if not cleaned or (
            abs(point[0] - cleaned[-1][0]) > 1e-9 or abs(point[1] - cleaned[-1][1]) > 1e-9
        ):
            cleaned.append(point)
    if abs(cleaned[0][0] - cleaned[-1][0]) < 1e-9 and abs(cleaned[0][1] - cleaned[-1][1]) < 1e-9:
        cleaned.pop()
    return cleaned if ccw else list(reversed(cleaned))


def extrude(
    outer: Sequence[Point],
    holes: Sequence[Sequence[Point]],
    thickness: float,
    z0: float = 0.0,
) -> list[Triangle]:
    outer_poly = list(outer)
    if _polygon_area(outer_poly) < 0:
        outer_poly = list(reversed(outer_poly))
    hole_polys = [list(hole) if _polygon_area(hole) < 0 else list(reversed(hole)) for hole in holes]
    if not holes:
        cap = _ear_clip(outer_poly)
    else:
        cap = _ear_clip(_bridge_holes(outer_poly, hole_polys))
    z1 = z0 + thickness
    triangles: list[Triangle] = []
    for a, b, c in cap:
        triangles.append(((a[0], a[1], z1), (b[0], b[1], z1), (c[0], c[1], z1)))
        triangles.append(((a[0], a[1], z0), (c[0], c[1], z0), (b[0], b[1], z0)))
    for loop in [outer_poly] + hole_polys:
        count = len(loop)
        for index in range(count):
            p = loop[index]
            q = loop[(index + 1) % count]
            b0 = (p[0], p[1], z0)
            b1 = (q[0], q[1], z0)
            t1 = (q[0], q[1], z1)
            t0 = (p[0], p[1], z1)
            triangles.append((b0, b1, t1))
            triangles.append((b0, t1, t0))
    return triangles


@dataclass(frozen=True)
class MeshStats:
    triangle_count: int
    vertex_count: int
    bbox_min: tuple[float, float, float]
    bbox_max: tuple[float, float, float]
    volume_mm3: float
    surface_area_mm2: float
    watertight: bool
    manifold: bool
    outward_normals: bool
    shell_count: int


def _weld(triangles: Iterable[Triangle]) -> tuple[list[Point3], list[tuple[int, int, int]]]:
    mapping: dict[tuple[float, float, float], int] = {}
    vertices: list[Point3] = []
    faces: list[tuple[int, int, int]] = []

    def index(point: Point3) -> int:
        key = (round(point[0], 6), round(point[1], 6), round(point[2], 6))
        if key not in mapping:
            mapping[key] = len(vertices)
            vertices.append(key)
        return mapping[key]

    for a, b, c in triangles:
        faces.append((index(a), index(b), index(c)))
    return vertices, faces


def _mesh_stats(triangles: Sequence[Triangle]) -> MeshStats:
    vertices, faces = _weld(triangles)
    edge_counts: dict[tuple[int, int], list[tuple[int, int]]] = {}
    for a, b, c in faces:
        if a == b or b == c or c == a:
            continue
        for u, v in ((a, b), (b, c), (c, a)):
            key = (min(u, v), max(u, v))
            edge_counts.setdefault(key, []).append((u, v))
    manifold = all(len(items) == 2 for items in edge_counts.values())
    watertight = manifold and all(item[0] != item[1] for item in edge_counts.values())
    outward = all(len(items) == 2 and items[0] != items[1] for items in edge_counts.values())
    # Connected components over shared edges.
    adjacency: dict[int, set[int]] = {}
    for items in edge_counts.values():
        if len(items) == 2:
            (u1, v1), (u2, v2) = items
            for u, v in ((u1, v1), (u2, v2)):
                adjacency.setdefault(u, set()).add(v)
                adjacency.setdefault(v, set()).add(u)
    seen: set[int] = set()
    shells = 0
    for vertex in range(len(vertices)):
        if vertex in seen:
            continue
        shells += 1
        stack = [vertex]
        while stack:
            node = stack.pop()
            if node in seen:
                continue
            seen.add(node)
            stack.extend(adjacency.get(node, set()) - seen)

    xs = [point[0] for point in vertices]
    ys = [point[1] for point in vertices]
    zs = [point[2] for point in vertices]
    volume = 0.0
    area = 0.0
    for va, vb, vc in triangles:
        x1, y1, z1 = va
        x2, y2, z2 = vb
        x3, y3, z3 = vc
        volume += (
            x1 * (y2 * z3 - y3 * z2) - y1 * (x2 * z3 - x3 * z2) + z1 * (x2 * y3 - x3 * y2)
        ) / 6.0
        ux, uy, uz = x2 - x1, y2 - y1, z2 - z1
        vx, vy, vz = x3 - x1, y3 - y1, z3 - z1
        cx = uy * vz - uz * vy
        cy = uz * vx - ux * vz
        cz = ux * vy - uy * vx
        area += 0.5 * math.sqrt(cx * cx + cy * cy + cz * cz)
    if volume < 0:
        outward = False
    return MeshStats(
        triangle_count=len(faces),
        vertex_count=len(vertices),
        bbox_min=(min(xs), min(ys), min(zs)),
        bbox_max=(max(xs), max(ys), max(zs)),
        volume_mm3=abs(volume),
        surface_area_mm2=area,
        watertight=watertight and volume > 0,
        manifold=manifold,
        outward_normals=outward and volume > 0,
        shell_count=shells,
    )


def _write_binary_stl(path: Path, triangles: Sequence[Triangle]) -> None:
    header = b"Project03 P3 binary STL - generated by cad/generate_stls.py"
    header = header[:80].ljust(80, b" ")
    chunks = [header, struct.pack("<I", len(triangles))]
    for a, b, c in triangles:
        ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        norm = math.sqrt(nx * nx + ny * ny + nz * nz)
        if norm > 0:
            nx, ny, nz = nx / norm, ny / norm, nz / norm
        chunks.append(
            struct.pack(
                "<12fH",
                nx,
                ny,
                nz,
                a[0],
                a[1],
                a[2],
                b[0],
                b[1],
                b[2],
                c[0],
                c[1],
                c[2],
                0,
            )
        )
    path.write_bytes(b"".join(chunks))


@dataclass(frozen=True)
class PrintProfile:
    material_key: str
    printer_class: str
    nozzle_mm: float
    layer_height_mm: float
    walls: int
    infill_pattern: str
    infill_percent: float
    orientation: str
    supports: str
    nozzle_temp_c: int
    bed_temp_c: int
    drying: str
    post_processing: str
    min_wall_mm: float
    min_feature_mm: float
    notes: str


@dataclass(frozen=True)
class PartSpec:
    part_id: str
    part_name: str
    file_stem: str
    quantity_per_robot: int
    material_key: str
    process: str
    thickness_mm: float
    outer: tuple[Point, ...]
    holes: tuple[tuple[Point, ...], ...]
    print_profile: PrintProfile


def _metal_profile(material: str, process: str) -> PrintProfile:
    return PrintProfile(
        material_key=material,
        printer_class="NOT_APPLICABLE_METAL_OR_COMPOSITE",
        nozzle_mm=0.0,
        layer_height_mm=0.0,
        walls=0,
        infill_pattern="solid",
        infill_percent=100.0,
        orientation="per drawing",
        supports="not applicable",
        nozzle_temp_c=0,
        bed_temp_c=0,
        drying="not applicable",
        post_processing=process,
        min_wall_mm=0.0,
        min_feature_mm=0.0,
        notes="Metal/composite part; machining, forming or layup per the P3 manufacturing specification.",
    )


def _polymer_profile(
    material: str,
    printer: str,
    layer: float,
    infill: float,
    pattern: str,
    orientation: str,
    supports: str,
    nozzle: int,
    bed: int,
    drying: str,
    post: str,
    min_wall: float,
    min_feature: float,
) -> PrintProfile:
    return PrintProfile(
        material_key=material,
        printer_class=printer,
        nozzle_mm=0.4,
        layer_height_mm=layer,
        walls=4,
        infill_pattern=pattern,
        infill_percent=infill,
        orientation=orientation,
        supports=supports,
        nozzle_temp_c=nozzle,
        bed_temp_c=bed,
        drying=drying,
        post_processing=post,
        min_wall_mm=min_wall,
        min_feature_mm=min_feature,
        notes="Prototype/fit-check profile only; not a flight-qualified process.",
    )


def _airfoil_outline(chord: float, thickness_ratio: float, camber_ratio: float) -> list[Point]:
    upper: list[Point] = []
    lower: list[Point] = []
    steps = 40
    for index in range(steps + 1):
        x = chord * (1.0 - math.cos(math.pi * index / steps)) / 2.0
        fraction = x / chord
        yt = (
            5.0
            * thickness_ratio
            * chord
            * (
                0.2969 * math.sqrt(max(fraction, 0.0))
                - 0.1260 * fraction
                - 0.3516 * fraction**2
                + 0.2843 * fraction**3
                - 0.1015 * fraction**4
            )
        )
        yc = 4.0 * camber_ratio * chord * fraction * (1.0 - fraction)
        upper.append((x, yc + yt))
        lower.append((x, yc - yt))
    return upper + list(reversed(lower[1:-1]))


def _teardrop_outline(length: float, radius: float) -> list[Point]:
    points: list[Point] = []
    for step in range(25):
        angle = math.radians(90.0 + 180.0 * step / 24.0)
        points.append((radius * math.cos(angle), radius * math.sin(angle)))
    tip = (length - radius, 0.0)
    points.append(tip)
    return points


def _bolt_circle(
    cx: float, cy: float, radius: float, count: int, hole_radius: float, segments: int = 12
) -> list[list[Point]]:
    holes: list[list[Point]] = []
    for index in range(count):
        angle = 2.0 * math.pi * index / count
        holes.append(
            circle(
                cx + radius * math.cos(angle),
                cy + radius * math.sin(angle),
                hole_radius,
                segments,
            )
        )
    return holes


def build_parts() -> list[PartSpec]:
    wing_rib_holes: list[list[Point]] = [
        circle(200.0, 0.0, 14.0, 20),
        circle(350.0, 0.0, 16.0, 20),
    ]
    frame_outer = circle(0.0, 0.0, 700.0, 64)
    frame_holes: list[list[Point]] = [circle(0.0, 0.0, 660.0, 64)]
    frame_holes.extend(_bolt_circle(0.0, 0.0, 680.0, 12, 6.0))
    rail_holes = [slot(-350.0 + index * 175.0, 0.0, 80.0, 18.0) for index in range(5)]
    guide_holes = [circle(0.0, 0.0, 45.0, 32)]
    guide_holes.extend(_bolt_circle(0.0, 0.0, 55.0, 4, 5.0))
    bracket_holes = [circle(0.0, 0.0, 30.0, 24)]
    bracket_holes.extend([circle(x, y, 8.0, 16) for x in (-60.0, 60.0) for y in (-32.0, 32.0)])
    seat_holes = [
        slot(-120.0, -100.0, 120.0, 18.0),
        slot(120.0, -100.0, 120.0, 18.0),
        slot(-120.0, 100.0, 120.0, 18.0),
        slot(120.0, 100.0, 120.0, 18.0),
        circle(0.0, 0.0, 30.0, 24),
    ]
    tray_holes = _bolt_circle(0.0, 0.0, 110.0, 8, 4.0)
    fairing_holes = [circle(60.0, 0.0, 6.0, 12)]

    return [
        PartSpec(
            part_id="PRT-03-001",
            part_name="Wing rib reference",
            file_stem="wing_rib_cfrp",
            quantity_per_robot=24,
            material_key="CFRP_PRIMARY",
            process="CFRP layup and machining",
            thickness_mm=6.0,
            outer=tuple(_airfoil_outline(600.0, 0.12, 0.02)),
            holes=tuple(tuple(hole) for hole in wing_rib_holes),
            print_profile=_metal_profile("CFRP_PRIMARY", "CFRP layup and machining"),
        ),
        PartSpec(
            part_id="PRT-03-002",
            part_name="Fuselage frame reference",
            file_stem="fuselage_frame_al",
            quantity_per_robot=16,
            material_key="AL7075_T6",
            process="CNC milling",
            thickness_mm=4.0,
            outer=tuple(frame_outer),
            holes=tuple(tuple(hole) for hole in frame_holes),
            print_profile=_metal_profile("AL7075_T6", "CNC milling"),
        ),
        PartSpec(
            part_id="PRT-03-003",
            part_name="Payload rack rail",
            file_stem="payload_rack_rail_al",
            quantity_per_robot=8,
            material_key="AL7075_T6",
            process="CNC milling",
            thickness_mm=8.0,
            outer=tuple(rounded_rect(1000.0, 80.0, 8.0)),
            holes=tuple(tuple(hole) for hole in rail_holes),
            print_profile=_metal_profile("AL7075_T6", "CNC milling"),
        ),
        PartSpec(
            part_id="PRT-03-004",
            part_name="Payload cell guide",
            file_stem="payload_cell_guide_pacf",
            quantity_per_robot=8,
            material_key="PA_CF",
            process="FDM prototype only",
            thickness_mm=5.0,
            outer=tuple(rounded_rect(140.0, 140.0, 12.0)),
            holes=tuple(tuple(hole) for hole in guide_holes),
            print_profile=_polymer_profile(
                "PA_CF",
                "industrial FDM",
                0.2,
                40.0,
                "gyroid",
                "flat on build plate",
                "none",
                280,
                80,
                "6 h at 80 C",
                "anneal 2 h at 90 C",
                0.8,
                1.0,
            ),
        ),
        PartSpec(
            part_id="PRT-03-005",
            part_name="Landing gear bracket",
            file_stem="landing_gear_bracket_ti",
            quantity_per_robot=2,
            material_key="TITANIUM_6AL4V",
            process="5-axis CNC milling",
            thickness_mm=10.0,
            outer=tuple(rounded_rect(160.0, 100.0, 12.0)),
            holes=tuple(tuple(hole) for hole in bracket_holes),
            print_profile=_metal_profile("TITANIUM_6AL4V", "5-axis CNC milling"),
        ),
        PartSpec(
            part_id="PRT-03-006",
            part_name="Crew seat pan",
            file_stem="seat_pan_al",
            quantity_per_robot=2,
            material_key="AL7075_T6",
            process="CNC milling and forming",
            thickness_mm=3.0,
            outer=tuple(rounded_rect(450.0, 400.0, 30.0)),
            holes=tuple(tuple(hole) for hole in seat_holes),
            print_profile=_metal_profile("AL7075_T6", "CNC milling and forming"),
        ),
        PartSpec(
            part_id="PRT-03-007",
            part_name="Avionics tray",
            file_stem="avionics_tray_al",
            quantity_per_robot=6,
            material_key="AL7075_T6",
            process="CNC milling",
            thickness_mm=2.5,
            outer=tuple(rounded_rect(500.0, 300.0, 8.0)),
            holes=tuple(tuple(hole) for hole in tray_holes),
            print_profile=_metal_profile("AL7075_T6", "CNC milling"),
        ),
        PartSpec(
            part_id="PRT-03-008",
            part_name="Antenna fairing",
            file_stem="antenna_fairing_asa",
            quantity_per_robot=4,
            material_key="ASA",
            process="FDM prototype only",
            thickness_mm=30.0,
            outer=tuple(_teardrop_outline(180.0, 40.0)),
            holes=tuple(tuple(hole) for hole in fairing_holes),
            print_profile=_polymer_profile(
                "ASA",
                "industrial FDM",
                0.2,
                25.0,
                "grid",
                "vertical, tip up",
                "yes",
                260,
                100,
                "4 h at 70 C",
                "vapour smoothing optional",
                1.0,
                1.2,
            ),
        ),
    ]


def generate(output_dir: Path = DEFAULT_OUTPUT_DIR) -> dict[str, Any]:
    parameters = json.loads(PARAMETERS_PATH.read_text(encoding="utf-8"))
    materials: dict[str, Any] = parameters["materials"]
    printer: dict[str, Any] = parameters["printer"]
    build = printer["build_volume_mm"]

    stl_dir = output_dir / "stl"
    stl_dir.mkdir(parents=True, exist_ok=True)

    generator_sha = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    parameters_sha = hashlib.sha256(PARAMETERS_PATH.read_bytes()).hexdigest()

    parts_manifest: list[dict[str, Any]] = []
    for part in build_parts():
        triangles = extrude(part.outer, part.holes, part.thickness_mm)
        stats = _mesh_stats(triangles)
        if not stats.watertight or not stats.manifold or stats.shell_count != 1:
            raise ValueError(
                f"{part.part_id} {part.file_stem}: invalid mesh "
                f"watertight={stats.watertight} manifold={stats.manifold} shells={stats.shell_count}"
            )
        bbox_size = [stats.bbox_max[i] - stats.bbox_min[i] for i in range(3)]
        printed = part.print_profile.printer_class != "NOT_APPLICABLE_METAL_OR_COMPOSITE"
        fits = (not printed) or all(bbox_size[i] <= build[i] for i in range(3))
        if not fits:
            raise ValueError(f"{part.part_id}: exceeds printer build volume {bbox_size}")
        density = float(materials[part.material_key]["density_g_cm3"])
        stl_path = stl_dir / f"{part.file_stem}.stl"
        _write_binary_stl(stl_path, triangles)
        stl_bytes = stl_path.read_bytes()
        profile = part.print_profile
        parts_manifest.append(
            {
                "part_id": part.part_id,
                "part_name": part.part_name,
                "file_stem": part.file_stem,
                "stl_file": f"stl/{part.file_stem}.stl",
                "quantity_per_robot": part.quantity_per_robot,
                "material_key": part.material_key,
                "process": part.process,
                "revision": parameters["revision"],
                "thickness_mm": part.thickness_mm,
                "triangle_count": stats.triangle_count,
                "vertex_count": stats.vertex_count,
                "bbox_min_mm": [round(value, 3) for value in stats.bbox_min],
                "bbox_max_mm": [round(value, 3) for value in stats.bbox_max],
                "bbox_size_mm": [round(value, 3) for value in bbox_size],
                "volume_mm3": round(stats.volume_mm3, 3),
                "surface_area_mm2": round(stats.surface_area_mm2, 3),
                "solid_mass_g": round(stats.volume_mm3 / 1000.0 * density, 3),
                "watertight": stats.watertight,
                "manifold": stats.manifold,
                "outward_normals": stats.outward_normals,
                "shell_count": stats.shell_count,
                "fits_build_volume": fits,
                "stl_sha256": hashlib.sha256(stl_bytes).hexdigest(),
                "stl_bytes": len(stl_bytes),
                "print_profile": {
                    "printer_class": profile.printer_class,
                    "nozzle_mm": profile.nozzle_mm,
                    "layer_height_mm": profile.layer_height_mm,
                    "walls": profile.walls,
                    "infill_pattern": profile.infill_pattern,
                    "infill_percent": profile.infill_percent,
                    "orientation": profile.orientation,
                    "supports": profile.supports,
                    "nozzle_temp_c": profile.nozzle_temp_c,
                    "bed_temp_c": profile.bed_temp_c,
                    "drying": profile.drying,
                    "post_processing": profile.post_processing,
                    "min_wall_mm": profile.min_wall_mm,
                    "min_feature_mm": profile.min_feature_mm,
                    "notes": profile.notes,
                },
            }
        )

    manifest: dict[str, Any] = {
        "schema_version": "1.0",
        "phase": parameters["phase"],
        "revision": parameters["revision"],
        "baseline_date": parameters["baseline_date"],
        "stl_format": "binary STL",
        "cad_kernel": "pure-Python 2.5D extrusion + ear-clip triangulation (stdlib only; SolidWorks/AutoCAD/OpenSCAD not installed)",
        "production_release": "NOT_RELEASED_FOR_PRODUCTION",
        "generator": {
            "name": "cad/generate_stls.py",
            "version": GENERATOR_VERSION,
            "source_sha256": generator_sha,
            "parameters_file": "data/design_parameters.json",
            "parameters_sha256": parameters_sha,
        },
        "printer_envelope_mm": build,
        "parts": parts_manifest,
        "summary": {
            "part_definitions": len(parts_manifest),
            "total_quantity_per_aircraft": sum(
                int(item["quantity_per_robot"]) for item in parts_manifest
            ),
            "all_watertight": all(item["watertight"] for item in parts_manifest),
            "all_manifold": all(item["manifold"] for item in parts_manifest),
            "all_fit_build_volume": all(item["fits_build_volume"] for item in parts_manifest),
            "total_solid_volume_mm3": round(
                sum(float(item["volume_mm3"]) for item in parts_manifest), 3
            ),
        },
    }
    manifest_path = output_dir / "stl_manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=False) + "\n", encoding="utf-8"
    )
    return manifest


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Output directory for stl/ and stl_manifest.json.",
    )
    return parser.parse_args(argv)


def main(argv: Sequence[str] | None = None) -> int:
    args = parse_args(argv)
    manifest = generate(args.output_dir)
    summary = manifest["summary"]
    print(
        f"Generated {summary['part_definitions']} STL parts "
        f"({summary['total_quantity_per_aircraft']} units per aircraft); "
        f"watertight={summary['all_watertight']} manifold={summary['all_manifold']} "
        f"fits_build_volume={summary['all_fit_build_volume']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
