"""Watertight 3D parametric Vitruvian temple portico models (IngeTrazo IFC & FreeCAD maker)."""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from .intercolumniation import (
    INTERCOLUMNIATION_SPECS,
    column_upper_diameter_ratio,
)

__all__ = [
    "TemplePorticoMesh3D",
    "build_temple_portico_3d",
    "export_freecad_maker_spec",
    "export_ingetrazo_ifc_spec",
    "export_obj",
    "verify_watertight",
]


@dataclass(frozen=True, slots=True)
class TemplePorticoMesh3D:
    """Closed 2-manifold 3D mesh of a complete Vitruvian temple portico."""

    species: str
    columns: int
    column_diameter_mm: Fraction
    vertices: tuple[tuple[float, float, float], ...]
    faces: tuple[tuple[int, int, int], ...]
    part_groups: dict[str, tuple[int, int]]
    column_centers_mm: tuple[float, ...]
    front_width_mm: float
    column_height_mm: float


def _append_box(
    verts: list[tuple[float, float, float]],
    faces: list[tuple[int, int, int]],
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    z0: float,
    z1: float,
) -> None:
    """Append a watertight outward-oriented box prism (8 vertices, 12 triangles)."""
    base = len(verts)
    verts.extend(
        [
            (x0, y0, z0),
            (x1, y0, z0),
            (x1, y1, z0),
            (x0, y1, z0),
            (x0, y0, z1),
            (x1, y0, z1),
            (x1, y1, z1),
            (x0, y1, z1),
        ]
    )
    local_tris = (
        (0, 2, 1), (0, 3, 2),  # bottom (-Z)
        (4, 5, 6), (4, 6, 7),  # top (+Z)
        (0, 1, 5), (0, 5, 4),  # front (-Y)
        (1, 2, 6), (1, 6, 5),  # right (+X)
        (2, 3, 7), (2, 7, 6),  # back (+Y)
        (3, 0, 4), (3, 4, 7),  # left (-X)
    )
    for a, b, c in local_tris:
        faces.append((base + a, base + b, base + c))


def _append_triangular_prism(
    verts: list[tuple[float, float, float]],
    faces: list[tuple[int, int, int]],
    x_left: float,
    x_right: float,
    y_front: float,
    y_back: float,
    z_base: float,
    z_apex: float,
) -> None:
    """Append a watertight triangular pediment prism extruded along Y (6 vertices, 8 triangles)."""
    base = len(verts)
    x_mid = 0.5 * (x_left + x_right)
    verts.extend(
        [
            (x_left, y_front, z_base),   # 0: front-left
            (x_right, y_front, z_base),  # 1: front-right
            (x_mid, y_front, z_apex),    # 2: front-apex
            (x_left, y_back, z_base),    # 3: back-left
            (x_right, y_back, z_base),   # 4: back-right
            (x_mid, y_back, z_apex),     # 5: back-apex
        ]
    )
    local_tris = (
        (0, 1, 2),              # front tympanum (-Y)
        (3, 5, 4),              # back tympanum (+Y)
        (0, 3, 4), (0, 4, 1),   # bottom (-Z)
        (1, 4, 5), (1, 5, 2),   # right roof slope (+X/+Z)
        (2, 5, 3), (2, 3, 0),   # left roof slope (-X/+Z)
    )
    for a, b, c in local_tris:
        faces.append((base + a, base + b, base + c))


def _append_tapered_column(
    verts: list[tuple[float, float, float]],
    faces: list[tuple[int, int, int]],
    cx: float,
    cy: float,
    r_bot: float,
    r_top: float,
    z0: float,
    z1: float,
    segments: int = 20,
) -> None:
    """Append a watertight tapered shaft frustum with capped bottom and top poles."""
    bot_pole = len(verts)
    verts.append((cx, cy, z0))
    r_bot_start = len(verts)
    for k in range(segments):
        th = (2.0 * math.pi * k) / segments
        verts.append((cx + r_bot * math.cos(th), cy + r_bot * math.sin(th), z0))
    r_top_start = len(verts)
    for k in range(segments):
        th = (2.0 * math.pi * k) / segments
        verts.append((cx + r_top * math.cos(th), cy + r_top * math.sin(th), z1))
    top_pole = len(verts)
    verts.append((cx, cy, z1))

    # Bottom cap (-Z)
    for k in range(segments):
        kn = (k + 1) % segments
        faces.append((bot_pole, r_bot_start + kn, r_bot_start + k))
    # Tapered shaft wall
    for k in range(segments):
        kn = (k + 1) % segments
        faces.append((r_bot_start + k, r_bot_start + kn, r_top_start + kn))
        faces.append((r_bot_start + k, r_top_start + kn, r_top_start + k))
    # Top cap (+Z)
    for k in range(segments):
        kn = (k + 1) % segments
        faces.append((top_pole, r_top_start + k, r_top_start + kn))


def verify_watertight(mesh: TemplePorticoMesh3D) -> tuple[int, int]:
    """Verify exact 2-manifold watertightness by counting directed half-edges.

    Args:
        mesh: Built :class:`TemplePorticoMesh3D` solid.

    Returns:
        ``(unpaired_edges, non_manifold_edges)`` — ``(0, 0)`` certifies strict watertightness.
    """
    counts: dict[tuple[int, int], int] = {}
    for a, b, c in mesh.faces:
        for u, v in ((a, b), (b, c), (c, a)):
            counts[(u, v)] = counts.get((u, v), 0) + 1
    non_manifold = sum(1 for n in counts.values() if n > 1)
    unpaired = sum(1 for (u, v), n in counts.items() if counts.get((v, u), 0) != n)
    return unpaired, non_manifold


def build_temple_portico_3d(
    species: str = "eustyle",
    *,
    columns: int = 6,
    column_diameter_mm: Fraction = Fraction(900),
    segments: int = 20,
) -> TemplePorticoMesh3D:
    """Construct a watertight 3D Vitruvian temple portico from exact Book III rules.

    Generates a 3-stepped crepidoma/stylobate, ``columns`` tapered columns spaced per
    :data:`INTERCOLUMNIATION_SPECS` (preserving the Eustyle ``3 D`` central bay), continuous
    entablature (architrave + frieze + cornice), and a 1/9-pitch triangular pediment.

    Args:
        species: Intercolumniation slug (``"pycnostyle"``, ``"systyle"``, ``"eustyle"``,
            ``"diastyle"``, or ``"araeostyle"``).
        columns: Even number of facade columns (4, 6, or 8).
        column_diameter_mm: Lower column diameter in millimeters (default ``900 mm``).
        segments: Radial tessellation segments per column.

    Returns:
        Watertight :class:`TemplePorticoMesh3D` mesh with ``verify_watertight(mesh) == (0, 0)``.
    """
    if species not in INTERCOLUMNIATION_SPECS:
        raise ValueError(f"Unknown species {species!r}; expected {sorted(INTERCOLUMNIATION_SPECS)}")
    if columns < 4 or columns % 2 != 0:
        raise ValueError(f"Temple portico requires an even column count >= 4, got {columns}")

    spec = INTERCOLUMNIATION_SPECS[species]
    d_mm = float(column_diameter_mm)
    col_h = float(spec.column_height_d) * d_mm
    # Convert height to Roman feet (~296 mm/ft) for Vitruvius III.3.12 exact diminution
    height_ft = col_h / 296.0
    upper_ratio = float(column_upper_diameter_ratio(round(height_ft)))
    r_bot = 0.5 * d_mm
    r_top = r_bot * upper_ratio

    # Exact bay center-to-center spacings
    bays_d = [spec.axial_spacing_d] * (columns - 1)
    bays_d[(columns - 1) // 2] = spec.central_axial_spacing_d
    span_axes_mm = float(sum(bays_d)) * d_mm
    front_width_mm = span_axes_mm + d_mm
    portico_depth_mm = 2.5 * d_mm

    col_centers: list[float] = []
    cx = -0.5 * span_axes_mm
    for idx in range(columns):
        col_centers.append(cx)
        if idx < len(bays_d):
            cx += float(bays_d[idx]) * d_mm

    verts: list[tuple[float, float, float]] = []
    faces: list[tuple[int, int, int]] = []
    groups: dict[str, tuple[int, int]] = {}

    # 1. Crepidoma / Stylobate (3 stepped slabs)
    f0 = len(faces)
    step_h = 0.25 * d_mm
    for s in range(3):
        over = (2 - s) * 0.35 * d_mm + 0.25 * d_mm
        z0 = s * step_h
        _append_box(
            verts,
            faces,
            -0.5 * front_width_mm - over,
            0.5 * front_width_mm + over,
            -0.5 * portico_depth_mm - over,
            0.5 * portico_depth_mm + over,
            z0,
            z0 + step_h,
        )
    groups["crepidoma"] = (f0, len(faces))
    z_stylo = 3.0 * step_h

    # 2. Front colonnade (plinths + tapered shafts + abacus capitals)
    f0 = len(faces)
    plinth_h = 0.25 * d_mm
    abacus_h = 0.25 * d_mm
    y_col = -0.5 * portico_depth_mm + 0.65 * d_mm
    for col_x in col_centers:
        _append_box(
            verts,
            faces,
            col_x - 0.65 * d_mm,
            col_x + 0.65 * d_mm,
            y_col - 0.65 * d_mm,
            y_col + 0.65 * d_mm,
            z_stylo,
            z_stylo + plinth_h,
        )
        _append_tapered_column(
            verts,
            faces,
            col_x,
            y_col,
            r_bot,
            r_top,
            z_stylo + plinth_h,
            z_stylo + col_h - abacus_h,
            segments=segments,
        )
        _append_box(
            verts,
            faces,
            col_x - 0.60 * d_mm,
            col_x + 0.60 * d_mm,
            y_col - 0.60 * d_mm,
            y_col + 0.60 * d_mm,
            z_stylo + col_h - abacus_h,
            z_stylo + col_h,
        )
    groups["columns"] = (f0, len(faces))
    z_entab = z_stylo + col_h

    # 3. Entablature (architrave + frieze + cornice = 2.0 D total)
    f0 = len(faces)
    entab_h = 2.0 * d_mm
    _append_box(
        verts,
        faces,
        -0.5 * front_width_mm - 0.15 * d_mm,
        0.5 * front_width_mm + 0.15 * d_mm,
        -0.5 * portico_depth_mm,
        0.5 * portico_depth_mm,
        z_entab,
        z_entab + entab_h,
    )
    groups["entablature"] = (f0, len(faces))
    z_ped = z_entab + entab_h

    # 4. Triangular Pediment (Book III Ch. 5.12: tympanum height = 1/9 corona span)
    f0 = len(faces)
    ped_span = front_width_mm + 0.5 * d_mm
    ped_h = ped_span / 9.0
    _append_triangular_prism(
        verts,
        faces,
        -0.5 * ped_span,
        0.5 * ped_span,
        -0.5 * portico_depth_mm - 0.15 * d_mm,
        0.5 * portico_depth_mm + 0.15 * d_mm,
        z_ped,
        z_ped + ped_h,
    )
    groups["pediment"] = (f0, len(faces))

    return TemplePorticoMesh3D(
        species=species,
        columns=columns,
        column_diameter_mm=column_diameter_mm,
        vertices=tuple(verts),
        faces=tuple(faces),
        part_groups=groups,
        column_centers_mm=tuple(col_centers),
        front_width_mm=front_width_mm,
        column_height_mm=col_h,
    )


def export_obj(mesh: TemplePorticoMesh3D) -> str:
    """Serialize a :class:`TemplePorticoMesh3D` to clean Wavefront ``.obj`` text."""
    lines = [
        f"# Vitruvius De Architectura 3D Portico ({mesh.species}, {mesh.columns} columns)",
        f"# D = {float(mesh.column_diameter_mm):.1f} mm, front = {mesh.front_width_mm:.1f} mm",
    ]
    for x, y, z in mesh.vertices:
        lines.append(f"v {x:.3f} {y:.3f} {z:.3f}")
    for gname, (start, end) in mesh.part_groups.items():
        lines.append(f"g {gname}")
        for a, b, c in mesh.faces[start:end]:
            lines.append(f"f {a + 1} {b + 1} {c + 1}")
    return "\n".join(lines) + "\n"


def export_ingetrazo_ifc_spec(mesh: TemplePorticoMesh3D) -> dict[str, Any]:
    """Export a structured IngeTrazo BIM/IFC scene descriptor for the temple portico."""
    unpaired, non_manifold = verify_watertight(mesh)
    return {
        "schema": "ingetrazo.ifc_portico.v1",
        "source": "phiarchitect/vitruvius",
        "ifc_entity": "IfcBuilding",
        "species": mesh.species,
        "columns": mesh.columns,
        "column_diameter_mm": float(mesh.column_diameter_mm),
        "front_width_mm": round(mesh.front_width_mm, 3),
        "column_height_mm": round(mesh.column_height_mm, 3),
        "watertight": unpaired == 0 and non_manifold == 0,
        "mesh_stats": {
            "vertices": len(mesh.vertices),
            "faces": len(mesh.faces),
            "unpaired_edges": unpaired,
            "non_manifold_edges": non_manifold,
        },
        "ifc_elements": [
            {"ifc_class": "IfcSlab", "part": "crepidoma", "description": "3-stepped stylobate"},
            {
                "ifc_class": "IfcColumn",
                "part": "columns",
                "count": mesh.columns,
                "centers_x_mm": [round(x, 3) for x in mesh.column_centers_mm],
            },
            {
                "ifc_class": "IfcBeam",
                "part": "entablature",
                "description": "Architrave, frieze & cornice",
            },
            {
                "ifc_class": "IfcRoof",
                "part": "pediment",
                "description": "1/9-pitch triangular pediment",
            },
        ],
    }


def export_freecad_maker_spec(mesh: TemplePorticoMesh3D) -> dict[str, Any]:
    """Export a parametric FreeCAD / ``phi-WORKS/maker`` fabrication profile specification."""
    return {
        "schema": "phi_works.maker.vitruvius_portico.v1",
        "units": "mm",
        "species": mesh.species,
        "columns": mesh.columns,
        "column_diameter_mm": float(mesh.column_diameter_mm),
        "front_width_mm": round(mesh.front_width_mm, 3),
        "column_height_mm": round(mesh.column_height_mm, 3),
        "column_centers_mm": [round(x, 3) for x in mesh.column_centers_mm],
        "part_face_ranges": {k: list(v) for k, v in mesh.part_groups.items()},
    }
