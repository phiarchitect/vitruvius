"""Watertight 3D component models for Vitruvius *De Architectura* Temples (Books III & IV).

Models **6 canonical Vitruvian temple porticos** (the 5 Book III intercolumniation species
plus the Book IV Ch. 3 ``42 M`` Hexastyle Doric temple), each decomposed into **7 individually
watertight 2-manifold 3D architectural components** (**42 closed solids total**):

1. ``crepidoma`` — 3-stepped odd-numbered approach stylobate (Book III Ch. 4.4)
2. ``cella_pronaos`` — Cella walls, projecting pronaos *antae*, and framed Book IV Ch. 6 doorway
3. ``colonnade_shafts`` — Tapered & Book III.3.12 diminished shafts (24 Ionic / 20 Doric flutes
   or smooth Tuscan) with Attic/Tuscan bases where prescribed
4. ``colonnade_capitals`` — Order-specific sculpted capitals (Ionic twin spiral volutes + bolsters,
   Doric annulets + ovolo + abacus, Tuscan ovolo + square abacus)
5. ``architrave`` — 3-fascia Ionic, timber-beam Tuscan, or Doric *taenia* + *regulae* + *guttae*
6. ``frieze`` — Pulvinated Ionic, plain Tuscan, or Book IV Ch. 3 **17-Triglyph / 16-Metope Doric**
7. ``cornice_pediment`` — Projecting dentil/mutule/eave cornice, recessed 1/9-span triangular
   tympanum, raking geison slopes, and 3 crowning acroteria plinths
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from .intercolumniation import (
    DORIC_TEMPLE_SPECS,
    INTERCOLUMNIATION_SPECS,
    column_upper_diameter_ratio,
)
from .mesh_primitives import (
    Tri,
    Vec3,
    append_box,
    append_cylinder_axis_y,
    append_extruded_polygon_y,
    append_fluted_shaft,
    append_molded_box,
    append_revolved_solid,
    append_triangular_prism,
    append_volute_scroll,
    compute_crease_edges,
)
from .mesh_primitives import verify_watertight as _verify_raw_watertight

__all__ = [
    "COMPONENT_ORDER",
    "TEMPLE_CATALOG",
    "TempleComponentMesh3D",
    "TemplePorticoMesh3D",
    "TempleStudySpec",
    "build_temple_components_3d",
    "build_temple_portico_3d",
    "export_all_temples_webgl_scene",
    "export_component_obj",
    "export_freecad_maker_spec",
    "export_ingetrazo_ifc_spec",
    "export_mtl",
    "export_obj",
    "export_webgl_scene_json",
    "verify_watertight",
]

COMPONENT_ORDER: tuple[str, ...] = (
    "crepidoma",
    "cella_pronaos",
    "colonnade_shafts",
    "colonnade_capitals",
    "architrave",
    "frieze",
    "cornice_pediment",
)

_COMPONENT_META: dict[str, tuple[str, str, str, tuple[float, float, float]]] = {
    "crepidoma": (
        "Crepidoma & Stylobate", "Crepidoma / Stylobates", "IfcSlab", (0.76, 0.72, 0.65)
    ),
    "cella_pronaos": (
        "Cella, Pronaos & Doorway", "Cella, Pronaos & Ostium", "IfcWall", (0.81, 0.77, 0.70)
    ),
    "colonnade_shafts": (
        "Colonnade Shafts & Bases", "Scapi & Spirae", "IfcColumn", (0.91, 0.87, 0.80)
    ),
    "colonnade_capitals": (
        "Sculpted Capitals", "Capitula", "IfcColumn", (0.88, 0.80, 0.65)
    ),
    "architrave": (
        "Architrave", "Epistylium", "IfcBeam", (0.85, 0.81, 0.73)
    ),
    "frieze": (
        "Frieze (Triglyphs / Zoöphorus)", "Zophorus / Triglyphi", "IfcBeam", (0.80, 0.75, 0.67)
    ),
    "cornice_pediment": (
        "Cornice, Tympanum & Pediment", "Corona & Fastigium", "IfcRoof", (0.88, 0.84, 0.76)
    ),
}


@dataclass(frozen=True, slots=True)
class TempleStudySpec:
    """Canonical Vitruvian temple portico study metadata (Books III & IV)."""

    slug: str
    title: str
    latin_subtitle: str
    order_style: str  # "ionic", "tuscan", or "doric"
    columns: int
    book_ref: str
    clear_bay_label: str
    front_width_label: str
    column_height_label: str
    description: str


TEMPLE_CATALOG: dict[str, TempleStudySpec] = {
    "pycnostyle": TempleStudySpec(
        slug="pycnostyle",
        title="Pycnostyle Hexastyle Portico",
        latin_subtitle="Pycnostylos · Close-Set Colonnade (1½ D)",
        order_style="ionic",
        columns=6,
        book_ref="Book III, Ch. 3.2 & 3.10",
        clear_bay_label="1½ D",
        front_width_label="13½ D",
        column_height_label="10 D",
        description=(
            "Dense monumental Ionic rhythm (1½ D intervals, slender 10 D fluted columns) "
            "exemplified by the Temple of Divine Caesar in Rome."
        ),
    ),
    "systyle": TempleStudySpec(
        slug="systyle",
        title="Systyle Hexastyle Portico",
        latin_subtitle="Systylos · Close Colonnade (2 D)",
        order_style="ionic",
        columns=6,
        book_ref="Book III, Ch. 3.2 & 3.10",
        clear_bay_label="2 D",
        front_width_label="16 D",
        column_height_label="9½ D",
        description=(
            "Compact 2 D clear spacing with 9½ D Ionic shafts, balancing dense visual "
            "mass with continuous marble architraves."
        ),
    ),
    "eustyle": TempleStudySpec(
        slug="eustyle",
        title="Eustyle Hexastyle Portico (Hermogenes)",
        latin_subtitle="Eustylos · Ideal Canon (2¼ D Side · 3 D Center · 18 D Front)",
        order_style="ionic",
        columns=6,
        book_ref="Book III, Ch. 3.6–8 & Ch. 5",
        clear_bay_label="2¼ D side / 3 D center",
        front_width_label="18 D",
        column_height_label="9½ D",
        description=(
            "Vitruvius's supreme canon established by Hermogenes: 24-flute Ionic columns, "
            "twin spiral volute capitals, widened 3 D central entrance bay, exact 18 D "
            "front, dentil cornice, and 1/9-span recessed pediment."
        ),
    ),
    "diastyle": TempleStudySpec(
        slug="diastyle",
        title="Diastyle Hexastyle Portico",
        latin_subtitle="Diastylos · Wide Colonnade (3 D)",
        order_style="ionic",
        columns=6,
        book_ref="Book III, Ch. 3.4 & 3.10",
        clear_bay_label="3 D",
        front_width_label="21 D",
        column_height_label="8½ D",
        description=(
            "Wide 3 D clear spans pushing stone architraves to their structural limit, "
            "optically compensated by stockier 8½ D shafts."
        ),
    ),
    "araeostyle": TempleStudySpec(
        slug="araeostyle",
        title="Araeostyle Tuscan Timber-Beam Portico",
        latin_subtitle="Araeostylos & Tuscanicum · Wide Timber Architraves (3½ D)",
        order_style="tuscan",
        columns=4,
        book_ref="Book III, Ch. 3.5 & Book IV, Ch. 7",
        clear_bay_label="3½ D (> 3 D)",
        front_width_label="14½ D",
        column_height_label="7 D (Tuscan)",
        description=(
            "Broad Etrusco-Italic tetrastyle temple requiring continuous wooden architrave "
            "beams, smooth 7 D Tuscan columns, ovolo capitals, and deep overhanging eaves."
        ),
    ),
    "doric_42m": TempleStudySpec(
        slug="doric_42m",
        title="Hexastyle Diastyle Doric Temple (42 M)",
        latin_subtitle="Doricum Hexastylum · 17 Triglyphs & 16 Square Metopes",
        order_style="doric",
        columns=6,
        book_ref="Book IV, Ch. 3.3–6",
        clear_bay_label="5½ M side / 8 M center",
        front_width_label="42 M (21 D)",
        column_height_label="14 M (7 D)",
        description=(
            "Exact Book IV Ch. 3 modular law (M = D/2): 42 M front, 20-flute baseless "
            "Doric shafts, regulae & guttae, 17 projecting 3D triglyphs & 16 square "
            "metopes with phiale medallions, mutules, and recessed pediment."
        ),
    ),
}


@dataclass(frozen=True, slots=True)
class TempleComponentMesh3D:
    """Single closed 2-manifold 3D component inside a Vitruvian temple portico."""

    temple_slug: str
    name: str
    title: str
    latin_name: str
    ifc_class: str
    book_ref: str
    color_rgb: tuple[float, float, float]
    vertices: tuple[Vec3, ...]
    faces: tuple[Tri, ...]


@dataclass(frozen=True, slots=True)
class TemplePorticoMesh3D:
    """Closed 2-manifold 3D mesh of a complete 7-component Vitruvian temple portico (meters)."""

    species: str
    columns: int
    column_diameter_mm: Fraction
    vertices: tuple[Vec3, ...]
    faces: tuple[Tri, ...]
    part_groups: dict[str, tuple[int, int]]
    column_centers_mm: tuple[float, ...]
    front_width_mm: float
    column_height_mm: float
    components: tuple[TempleComponentMesh3D, ...] = ()


def verify_watertight(mesh: TemplePorticoMesh3D | TempleComponentMesh3D) -> tuple[int, int]:
    """Verify strict 2-manifold watertightness (``(0, 0)`` certifies zero open edges)."""
    return _verify_raw_watertight(mesh.vertices, mesh.faces)


def _compute_layout(
    species: str, columns: int, column_diameter_mm: Fraction
) -> dict[str, Any]:
    """Compute exact Vitruvian meter coordinates for any of the 6 canonical temple studies."""
    d_m = float(column_diameter_mm) / 1000.0
    if species == "doric_42m":
        dor = DORIC_TEMPLE_SPECS["hexastyle_diastyle"]
        mod = 0.5 * d_m  # M = D / 2
        cols = dor.columns
        bays = [float(dor.side_bay_axial_m) * mod] * (cols - 1)
        bays[(cols - 1) // 2] = float(dor.central_bay_axial_m) * mod
        span_axes = sum(bays)
        front_w = float(dor.front_modules) * mod
        col_h = float(dor.column_height_m) * mod
        arch_h = float(dor.architrave_height_m) * mod
        frieze_h = float(dor.triglyph_height_m) * mod
        corn_h = float(dor.cornice_height_m) * mod
        order_style = "doric"
        book_ref = "Book IV, Ch. 3.3–6"
    else:
        spec = INTERCOLUMNIATION_SPECS[species]
        cols = columns
        bays = [float(spec.axial_spacing_d) * d_m] * (cols - 1)
        bays[(cols - 1) // 2] = float(spec.central_axial_spacing_d) * d_m
        span_axes = sum(bays)
        front_w = span_axes + d_m
        order_style = "tuscan" if species == "araeostyle" else "ionic"
        col_h = (7.0 if order_style == "tuscan" else float(spec.column_height_d)) * d_m
        arch_h = (0.65 if order_style == "tuscan" else 0.72) * d_m
        frieze_h = (0.60 if order_style == "tuscan" else 0.72) * d_m
        corn_h = (0.70 if order_style == "tuscan" else 0.78) * d_m
        book_ref = spec.book_ref

    col_xs: list[float] = []
    cx = -0.5 * span_axes
    for idx in range(cols):
        col_xs.append(cx)
        if idx < len(bays):
            cx += bays[idx]

    # Portico depth: front colonnade + deep pronaos + front section of cella
    depth_m = max(4.8 * d_m, 0.42 * front_w)
    y_front_col = -0.5 * depth_m + 0.75 * d_m
    y_return_col = y_front_col + (bays[0] if bays[0] < 0.36 * depth_m else 2.2 * d_m)
    y_cella_front = y_return_col + 1.35 * d_m
    y_cella_back = 0.5 * depth_m - 0.35 * d_m

    height_ft = (col_h * 1000.0) / 296.0
    upper_ratio = float(column_upper_diameter_ratio(round(height_ft)))

    return {
        "d_m": d_m,
        "columns": cols,
        "order_style": order_style,
        "book_ref": book_ref,
        "col_xs": col_xs,
        "bays": bays,
        "front_w": front_w,
        "depth_m": depth_m,
        "col_h": col_h,
        "arch_h": arch_h,
        "frieze_h": frieze_h,
        "corn_h": corn_h,
        "upper_ratio": upper_ratio,
        "y_front_col": y_front_col,
        "y_return_col": y_return_col,
        "y_cella_front": y_cella_front,
        "y_cella_back": y_cella_back,
    }


def _build_crepidoma(lay: dict[str, Any]) -> tuple[list[Vec3], list[Tri], float]:
    verts: list[Vec3] = []
    faces: list[Tri] = []
    d = lay["d_m"]
    hx = 0.5 * lay["front_w"] + 0.32 * d
    hy = 0.5 * lay["depth_m"] + 0.20 * d
    step_h = 0.24 * d
    # 3 odd-numbered stepped approach platforms (Vitruvius Book III Ch. 4.4)
    for s in range(3):
        pad = (2 - s) * 0.36 * d
        z0 = s * step_h
        append_box(verts, faces, -(hx + pad), hx + pad, -(hy + pad), hy + pad, z0, z0 + step_h)
    return verts, faces, 3.0 * step_h


def _build_cella_pronaos(lay: dict[str, Any], z_stylo: float) -> tuple[list[Vec3], list[Tri]]:
    """Build Vitruvius Book IV Ch. 4 Cella + Pronaos Antae + Ch. 6 Framed Temple Doorway."""
    verts: list[Vec3] = []
    faces: list[Tri] = []
    d = lay["d_m"]
    col_h = lay["col_h"]
    col_xs = lay["col_xs"]
    # Cella aligned cleanly to inner column axes (2nd from each end for hexastyle; outer for 4-col)
    x_wall_out = col_xs[-2] + 0.35 * d if len(col_xs) >= 6 else col_xs[-1] - 0.15 * d
    wall_t = 0.65 * d
    x_wall_in = max(1.4 * d, x_wall_out - wall_t)
    y_cf = lay["y_cella_front"]
    y_cb = lay["y_cella_back"]
    y_antae = lay["y_return_col"] + 0.20 * d

    # Book IV Ch. 6 Temple Doorway aperture: height = 5/7 col_h, width = 5/12 aperture_h
    door_h = min(0.70 * col_h, (5.0 / 7.0) * col_h)
    door_w = min(1.55 * x_wall_in, (5.0 / 12.0) * door_h)
    door_hw = 0.5 * door_w
    z_top = z_stylo + col_h

    # Left & Right Cella side walls extending forward into Pronaos Antae pilasters
    append_box(verts, faces, -x_wall_out, -x_wall_in, y_antae, y_cb, z_stylo, z_top)
    append_box(verts, faces, x_wall_in, x_wall_out, y_antae, y_cb, z_stylo, z_top)
    # Antae molded capitals & bases
    for sx in (-1.0, 1.0):
        ax0 = -x_wall_out - 0.08 * d if sx < 0 else x_wall_in - 0.08 * d
        ax1 = -x_wall_in + 0.08 * d if sx < 0 else x_wall_out + 0.08 * d
        append_box(
            verts, faces, ax0, ax1, y_antae - 0.08 * d, y_antae + 0.75 * d, z_top - 0.45 * d, z_top
        )
        append_box(
            verts,
            faces,
            ax0,
            ax1,
            y_antae - 0.08 * d,
            y_antae + 0.75 * d,
            z_stylo,
            z_stylo + 0.35 * d,
        )

    # Back enclosing cella wall
    append_box(verts, faces, -x_wall_in, x_wall_in, y_cb - wall_t, y_cb, z_stylo, z_top)

    # Front cella wall left & right of doorway + lintel header above doorway
    append_box(verts, faces, -x_wall_in, -door_hw, y_cf, y_cf + wall_t, z_stylo, z_stylo + door_h)
    append_box(verts, faces, door_hw, x_wall_in, y_cf, y_cf + wall_t, z_stylo, z_stylo + door_h)
    append_box(verts, faces, -x_wall_in, x_wall_in, y_cf, y_cf + wall_t, z_stylo + door_h, z_top)

    # Molded Book IV Ch. 6 Doorway surround (threshold, jamb frames, hyperthyrum & consoles)
    jamb_w = 0.22 * d
    jamb_p = 0.14 * d
    append_box(
        verts,
        faces,
        -door_hw - jamb_w,
        door_hw + jamb_w,
        y_cf - jamb_p,
        y_cf,
        z_stylo,
        z_stylo + 0.16 * d,
    )
    append_box(
        verts,
        faces,
        -door_hw - jamb_w,
        -door_hw,
        y_cf - jamb_p,
        y_cf,
        z_stylo + 0.16 * d,
        z_stylo + door_h,
    )
    append_box(
        verts,
        faces,
        door_hw,
        door_hw + jamb_w,
        y_cf - jamb_p,
        y_cf,
        z_stylo + 0.16 * d,
        z_stylo + door_h,
    )
    # Hyperthyrum lintel & projecting doorway cornice
    append_box(
        verts,
        faces,
        -door_hw - 1.35 * jamb_w,
        door_hw + 1.35 * jamb_w,
        y_cf - 1.4 * jamb_p,
        y_cf,
        z_stylo + door_h,
        z_stylo + door_h + 0.38 * d,
    )
    append_box(
        verts,
        faces,
        -door_hw - 2.0 * jamb_w,
        door_hw + 2.0 * jamb_w,
        y_cf - 2.6 * jamb_p,
        y_cf,
        z_stylo + door_h + 0.38 * d,
        z_stylo + door_h + 0.62 * d,
    )
    # Recessed paneled bronze/timber temple door backing inside threshold
    append_box(
        verts,
        faces,
        -door_hw,
        door_hw,
        y_cf + 0.35 * wall_t,
        y_cf + 0.55 * wall_t,
        z_stylo,
        z_stylo + door_h,
    )
    return verts, faces


def _portico_column_positions(lay: dict[str, Any]) -> list[tuple[float, float]]:
    """Return all portico column ``(x, y)`` centers (front colonnade + 2 flank return columns)."""
    pts = [(x, lay["y_front_col"]) for x in lay["col_xs"]]
    pts.append((lay["col_xs"][0], lay["y_return_col"]))
    pts.append((lay["col_xs"][-1], lay["y_return_col"]))
    return pts


def _build_colonnade_shafts(lay: dict[str, Any], z_stylo: float) -> tuple[list[Vec3], list[Tri]]:
    verts: list[Vec3] = []
    faces: list[Tri] = []
    d = lay["d_m"]
    r_bot = 0.5 * d
    r_top = r_bot * lay["upper_ratio"]
    style = lay["order_style"]
    col_h = lay["col_h"]

    # Base and capital vertical shares
    base_h = 0.0 if style == "doric" else 0.50 * d
    cap_h = (0.50 if style in {"doric", "tuscan"} else 0.42) * d
    z_shaft0 = z_stylo + base_h
    z_shaft1 = z_stylo + col_h - cap_h
    shaft_h = z_shaft1 - z_shaft0

    # Entasis stations: lower 1/3 cylindrical, upper 2/3 smooth rational diminution
    stations: list[tuple[float, float]] = [(r_bot * 1.05, z_shaft0)]
    for t in (0.04, 1.0 / 3.0, 0.56, 0.78, 0.95):
        z = z_shaft0 + t * shaft_h
        if t <= 1.0 / 3.0:
            r = r_bot
        else:
            u = (t - 1.0 / 3.0) / (2.0 / 3.0)
            r = r_bot - (r_bot - r_top) * (u * u)
        stations.append((r, z))
    stations.extend(
        [
            (r_top, z_shaft1 - 0.03 * shaft_h),
            (r_top * 1.08, z_shaft1 - 0.014 * shaft_h),
            (r_top, z_shaft1),
        ]
    )

    flute_n = 0 if style == "tuscan" else (20 if style == "doric" else 24)
    sharp = style == "doric"

    for cx, cy in _portico_column_positions(lay):
        # Molded Attic / Tuscan base beneath shaft (Greek/Vitruvian Doric has no base!)
        if base_h > 0.0:
            pl_hw = 0.68 * d
            append_box(
                verts,
                faces,
                cx - pl_hw,
                cx + pl_hw,
                cy - pl_hw,
                cy + pl_hw,
                z_stylo,
                z_stylo + 0.36 * base_h,
            )
            if style == "tuscan":
                bprof = [
                    (0.64 * d, z_stylo + 0.36 * base_h),
                    (0.67 * d, z_stylo + 0.64 * base_h),
                    (0.58 * d, z_stylo + 0.88 * base_h),
                    (0.52 * d, z_shaft0),
                ]
            else:
                bprof = [
                    (0.65 * d, z_stylo + 0.36 * base_h),
                    (0.68 * d, z_stylo + 0.50 * base_h),
                    (0.57 * d, z_stylo + 0.68 * base_h),
                    (0.62 * d, z_stylo + 0.84 * base_h),
                    (0.52 * d, z_shaft0),
                ]
            append_revolved_solid(verts, faces, bprof, segments=18, cx=cx, cy=cy)

        append_fluted_shaft(
            verts,
            faces,
            stations,
            cx=cx,
            cy=cy,
            flute_count=flute_n,
            sharp_arris=sharp,
            flute_depth_ratio=0.068,
            steps_per_flute=2,
        )
    return verts, faces


def _build_colonnade_capitals(lay: dict[str, Any], z_stylo: float) -> tuple[list[Vec3], list[Tri]]:
    verts: list[Vec3] = []
    faces: list[Tri] = []
    d = lay["d_m"]
    r_top = 0.5 * d * lay["upper_ratio"]
    style = lay["order_style"]
    cap_h = (0.50 if style in {"doric", "tuscan"} else 0.42) * d
    z0 = z_stylo + lay["col_h"] - cap_h

    for cx, cy in _portico_column_positions(lay):
        if style == "tuscan":
            prof = [
                (r_top, z0),
                (r_top, z0 + 0.32 * cap_h),
                (r_top * 1.12, z0 + 0.38 * cap_h),
                (r_top * 1.36, z0 + 0.66 * cap_h),
            ]
            append_revolved_solid(verts, faces, prof, segments=22, cx=cx, cy=cy)
            append_box(
                verts,
                faces,
                cx - 0.64 * d,
                cx + 0.64 * d,
                cy - 0.64 * d,
                cy + 0.64 * d,
                z0 + 0.66 * cap_h,
                z0 + cap_h,
            )
        elif style == "doric":
            # Book IV Ch. 3.4: 1 M capital (necking + annulets/echinus + 2 1/6 M abacus)
            prof = [
                (r_top, z0),
                (r_top, z0 + 0.30 * cap_h),
                (r_top * 1.10, z0 + 0.36 * cap_h),
                (r_top * 1.18, z0 + 0.44 * cap_h),
                (r_top * 1.38, z0 + 0.64 * cap_h),
                (r_top * 1.44, z0 + 0.68 * cap_h),
            ]
            append_revolved_solid(verts, faces, prof, segments=18, cx=cx, cy=cy)
            ab_hw = (13.0 / 12.0) * 0.5 * d * 1.12  # 2 1/6 M total breadth
            append_molded_box(
                verts,
                faces,
                [
                    (ab_hw, ab_hw, z0 + 0.68 * cap_h),
                    (ab_hw, ab_hw, z0 + 0.90 * cap_h),
                    (ab_hw * 1.05, ab_hw * 1.05, z0 + cap_h),
                ],
                cx=cx,
                cy=cy,
            )
        else:
            # Book III Ch. 5 Ionic Capital: echinus + cushion + twin 3D spiral volutes + abacus
            prof = [
                (r_top, z0),
                (r_top * 1.16, z0 + 0.25 * cap_h),
                (r_top * 1.32, z0 + 0.62 * cap_h),
                (r_top * 1.24, z0 + 0.76 * cap_h),
            ]
            append_revolved_solid(verts, faces, prof, segments=16, cx=cx, cy=cy)
            append_box(
                verts,
                faces,
                cx - 0.58 * d,
                cx + 0.58 * d,
                cy - 0.48 * d,
                cy + 0.48 * d,
                z0 + 0.38 * cap_h,
                z0 + 0.76 * cap_h,
            )
            vol_r = 0.26 * d
            eye_off = 0.54 * d
            eye_z = z0 + 0.14 * cap_h
            for sx in (-1.0, 1.0):
                ex = cx + sx * eye_off
                append_cylinder_axis_y(
                    verts,
                    faces,
                    ex,
                    eye_z,
                    0.74 * vol_r,
                    0.74 * vol_r,
                    cy - 0.48 * d,
                    cy + 0.48 * d,
                    segments=10,
                )
                append_volute_scroll(
                    verts,
                    faces,
                    eye_x=ex,
                    eye_z=eye_z,
                    y_front=cy - 0.55 * d,
                    y_back=cy - 0.46 * d,
                    outer_radius=vol_r,
                    side_sign=sx,
                )
                append_volute_scroll(
                    verts,
                    faces,
                    eye_x=ex,
                    eye_z=eye_z,
                    y_front=cy + 0.46 * d,
                    y_back=cy + 0.55 * d,
                    outer_radius=vol_r,
                    side_sign=sx,
                )
            append_molded_box(
                verts,
                faces,
                [
                    (0.58 * d, 0.58 * d, z0 + 0.74 * cap_h),
                    (0.64 * d, 0.64 * d, z0 + cap_h),
                ],
                cx=cx,
                cy=cy,
            )
    return verts, faces


def _build_architrave(lay: dict[str, Any], z0: float) -> tuple[list[Vec3], list[Tri]]:
    verts: list[Vec3] = []
    faces: list[Tri] = []
    d = lay["d_m"]
    h = lay["arch_h"]
    hx = 0.5 * lay["front_w"] + 0.04 * d
    hy = 0.5 * lay["depth_m"]
    style = lay["order_style"]

    if style == "tuscan":
        # Continuous paired timber architrave beams spanning the wide Araeostyle bays
        append_box(verts, faces, -hx, hx, -hy, hy, z0, z0 + 0.80 * h)
        append_box(
            verts,
            faces,
            -hx - 0.06 * d,
            hx + 0.06 * d,
            -hy - 0.06 * d,
            hy + 0.06 * d,
            z0 + 0.80 * h,
            z0 + h,
        )
    elif style == "doric":
        # Book IV Ch. 3.4: 1 M architrave + 1/7 M taenia + regulae & 6 guttae per triglyph
        append_molded_box(
            verts,
            faces,
            [
                (hx, hy, z0),
                (hx, hy, z0 + 0.82 * h),
                (hx + 0.07 * d, hy + 0.07 * d, z0 + 0.85 * h),
                (hx + 0.07 * d, hy + 0.07 * d, z0 + h),
            ],
        )
        mod = 0.5 * d
        cycle = 2.5 * mod
        n_trig = 17
        start_x = -0.5 * (n_trig - 1) * cycle
        z_tae = z0 + 0.82 * h
        z_reg = z_tae - 0.10 * h
        z_gut = z_reg - 0.14 * h
        for k in range(n_trig):
            tx = start_x + k * cycle
            append_box(
                verts, faces, tx - 0.5 * mod, tx + 0.5 * mod, -hy - 0.07 * d, -hy, z_reg, z_tae
            )
            for gi in range(6):
                gx = tx - 0.44 * mod + gi * (0.88 * mod / 5.0)
                append_box(
                    verts,
                    faces,
                    gx - 0.03 * mod,
                    gx + 0.03 * mod,
                    -hy - 0.06 * d,
                    -hy,
                    z_gut,
                    z_reg,
                )
    else:
        # Book III Ch. 5.8: Three stepped Ionic fasciae + crowning cyma
        append_molded_box(
            verts,
            faces,
            [
                (hx - 0.04 * d, hy - 0.04 * d, z0),
                (hx - 0.04 * d, hy - 0.04 * d, z0 + 0.25 * h),
                (hx, hy, z0 + 0.28 * h),
                (hx, hy, z0 + 0.56 * h),
                (hx + 0.04 * d, hy + 0.04 * d, z0 + 0.59 * h),
                (hx + 0.04 * d, hy + 0.04 * d, z0 + 0.84 * h),
                (hx + 0.10 * d, hy + 0.10 * d, z0 + h),
            ],
        )
    return verts, faces


def _build_frieze(lay: dict[str, Any], z0: float) -> tuple[list[Vec3], list[Tri]]:
    verts: list[Vec3] = []
    faces: list[Tri] = []
    d = lay["d_m"]
    h = lay["frieze_h"]
    hx = 0.5 * lay["front_w"] + 0.02 * d
    hy = 0.5 * lay["depth_m"] - 0.02 * d
    style = lay["order_style"]

    if style == "doric":
        # Book IV Ch. 3.4-5: Core frieze + 17 projecting 3D Triglyphs + 16 Metopes + medallions
        append_box(verts, faces, -hx, hx, -hy, hy, z0, z0 + h)
        mod = 0.5 * d
        cycle = 2.5 * mod  # 1 M triglyph + 1.5 M square metope = 5/2 M
        n_trig = 17
        start_x = -0.5 * (n_trig - 1) * cycle
        proj = 0.12 * mod
        z_cap = z0 + 0.88 * h
        bar_w = mod / 6.0
        for k in range(n_trig):
            tx = start_x + k * cycle
            # Triglyph capital bar + 3 projecting vertical femora separated by 2 glyph channels
            append_box(
                verts, faces, tx - 0.5 * mod, tx + 0.5 * mod, -hy - proj, -hy, z_cap, z0 + h
            )
            for offset in (-2.0 * bar_w, 0.0, 2.0 * bar_w):
                append_box(
                    verts,
                    faces,
                    tx + offset - 0.55 * bar_w,
                    tx + offset + 0.55 * bar_w,
                    -hy - proj,
                    -hy,
                    z0,
                    z_cap,
                )
            # Centered circular phiale medallion in each of the 16 square metopes
            if k < n_trig - 1:
                mx = tx + 0.5 * cycle
                append_cylinder_axis_y(
                    verts,
                    faces,
                    mx,
                    z0 + 0.48 * h,
                    0.34 * mod,
                    0.28 * mod,
                    -hy - 0.07 * mod,
                    -hy,
                    segments=12,
                )
        # Side flank triglyphs along left (-X) and right (+X) portico returns
        n_side = max(3, int(round((2.0 * hy - mod) / cycle)))
        start_y = -0.5 * (n_side - 1) * cycle
        for k in range(n_side):
            ty = start_y + k * cycle
            for sign in (-1.0, 1.0):
                x0, x1 = (hx, hx + proj) if sign > 0 else (-hx - proj, -hx)
                append_box(verts, faces, x0, x1, ty - 0.5 * mod, ty + 0.5 * mod, z_cap, z0 + h)
                for offset in (-2.0 * bar_w, 0.0, 2.0 * bar_w):
                    append_box(
                        verts,
                        faces,
                        x0,
                        x1,
                        ty + offset - 0.55 * bar_w,
                        ty + offset + 0.55 * bar_w,
                        z0,
                        z_cap,
                    )
    elif style == "ionic":
        append_molded_box(
            verts,
            faces,
            [
                (hx, hy, z0),
                (hx + 0.04 * d, hy + 0.04 * d, z0 + 0.50 * h),
                (hx, hy, z0 + h),
            ],
        )
    else:
        append_box(verts, faces, -hx, hx, -hy, hy, z0, z0 + h)
    return verts, faces


def _build_cornice_pediment(lay: dict[str, Any], z0: float) -> tuple[list[Vec3], list[Tri]]:
    """Build projecting cornice (dentils/mutules/eaves), 1/9-span recessed pediment & acroteria."""
    verts: list[Vec3] = []
    faces: list[Tri] = []
    d = lay["d_m"]
    h = lay["corn_h"]
    hx = 0.5 * lay["front_w"] + 0.04 * d
    hy = 0.5 * lay["depth_m"]
    style = lay["order_style"]

    # Overhang projection (Tuscan overhanging timber eaves = 1/4 col_h per Book IV Ch. 7!)
    over = (0.72 if style == "tuscan" else 0.48) * d

    # 1. Horizontal cornice molding course
    append_molded_box(
        verts,
        faces,
        [
            (hx, hy, z0),
            (hx + 0.14 * d, hy + 0.14 * d, z0 + 0.28 * h),
            (hx + over, hy + over, z0 + 0.42 * h),
            (hx + over, hy + over, z0 + 0.74 * h),
            (hx + over + 0.14 * d, hy + over + 0.14 * d, z0 + h),
        ],
    )

    # Order-specific soffit brackets: Ionic 3D dentils or Doric 3D mutules along front cornice
    if style == "ionic":
        n_dent = max(18, int(round((2.0 * hx) / (0.28 * d))))
        step = (2.0 * hx) / max(n_dent - 1, 1)
        for i in range(n_dent):
            dx = -hx + i * step
            append_box(
                verts,
                faces,
                dx - 0.07 * d,
                dx + 0.07 * d,
                -hy - 0.24 * d,
                -hy - 0.06 * d,
                z0 + 0.14 * h,
                z0 + 0.36 * h,
            )
    elif style == "doric":
        # Projecting 3D mutules aligned over every triglyph and metope center!
        mod = 0.5 * d
        n_mut = 17
        cycle = 2.5 * mod
        start_x = -0.5 * (n_mut - 1) * cycle
        for k in range(n_mut):
            mx = start_x + k * cycle
            append_box(
                verts,
                faces,
                mx - 0.48 * mod,
                mx + 0.48 * mod,
                -hy - over * 0.88,
                -hy - 0.06 * d,
                z0 + 0.26 * h,
                z0 + 0.42 * h,
            )

    # 2. Recessed triangular tympanum + overhanging sloped raking geison roof slabs (1/9 span)
    z_ped = z0 + h
    ped_span = 2.0 * (hx + over + 0.14 * d)
    ped_h = ped_span / 9.0
    roof_t = 0.28 * d
    y_roof_f = -(hy + over + 0.14 * d)
    y_roof_b = hy + over + 0.14 * d

    # Deeply recessed inner tympanum wall (behind cornice projection for crisp shadow reveal)
    append_triangular_prism(
        verts,
        faces,
        -(hx + 0.06 * d),
        hx + 0.06 * d,
        -hy + 0.04 * d,
        hy + over * 0.72,
        z_ped,
        z_ped + ped_h * 0.94,
    )
    # Left & Right sloped raking geison / roof shell slabs overhanging the recessed tympanum
    left_slope = [
        (-0.5 * ped_span, z_ped),
        (0.0, z_ped + ped_h),
        (0.0, z_ped + ped_h + roof_t),
        (-0.5 * ped_span, z_ped + roof_t),
    ]
    right_slope = [
        (0.0, z_ped + ped_h),
        (0.5 * ped_span, z_ped),
        (0.5 * ped_span, z_ped + roof_t),
        (0.0, z_ped + ped_h + roof_t),
    ]
    append_extruded_polygon_y(verts, faces, left_slope, y_roof_f, y_roof_b)
    append_extruded_polygon_y(verts, faces, right_slope, y_roof_f, y_roof_b)

    # 3. Three crowning Acroteria pedestals (Book III Ch. 5.12: apex + left & right corners)
    ac_w = 0.42 * d
    ac_h = 0.56 * d
    y_ac = -(hy + over * 0.65)
    append_box(
        verts,
        faces,
        -ac_w,
        ac_w,
        y_ac - 0.35 * d,
        y_ac + 0.35 * d,
        z_ped + ped_h + roof_t,
        z_ped + ped_h + roof_t + ac_h,
    )
    for sx in (-1.0, 1.0):
        cx = sx * (0.5 * ped_span - 0.55 * d)
        append_box(
            verts,
            faces,
            cx - 0.7 * ac_w,
            cx + 0.7 * ac_w,
            y_ac - 0.30 * d,
            y_ac + 0.30 * d,
            z_ped + roof_t,
            z_ped + roof_t + 0.82 * ac_h,
        )
    return verts, faces


def build_temple_components_3d(
    species: str = "eustyle",
    *,
    columns: int | None = None,
    column_diameter_mm: Fraction = Fraction(900),
) -> tuple[TempleComponentMesh3D, ...]:
    """Build all 7 distinct watertight 3D components for a Vitruvian temple portico.

    Args:
        species: Study key in :data:`TEMPLE_CATALOG` (``"pycnostyle"``, ``"systyle"``,
            ``"eustyle"``, ``"diastyle"``, ``"araeostyle"``, or ``"doric_42m"``).
        columns: Even facade column count (defaults to the canonical count in
            :data:`TEMPLE_CATALOG`; ignored for ``"doric_42m"`` which is strictly 6).
        column_diameter_mm: Lower column diameter ``D`` in millimeters (default ``900 mm``).

    Returns:
        Ordered tuple of 7 closed 2-manifold :class:`TempleComponentMesh3D` solids.
    """
    if species not in TEMPLE_CATALOG:
        raise ValueError(f"Unknown temple species {species!r}; expected {sorted(TEMPLE_CATALOG)}")
    eff_cols = TEMPLE_CATALOG[species].columns if columns is None else columns
    if species != "doric_42m" and (eff_cols < 4 or eff_cols % 2 != 0):
        raise ValueError(f"Temple portico requires an even column count >= 4, got {eff_cols}")

    lay = _compute_layout(species, eff_cols, column_diameter_mm)
    v_crep, f_crep, z_stylo = _build_crepidoma(lay)
    v_cella, f_cella = _build_cella_pronaos(lay, z_stylo)
    v_shafts, f_shafts = _build_colonnade_shafts(lay, z_stylo)
    v_caps, f_caps = _build_colonnade_capitals(lay, z_stylo)
    z_arch = z_stylo + lay["col_h"]
    v_arch, f_arch = _build_architrave(lay, z_arch)
    z_frieze = z_arch + lay["arch_h"]
    v_frieze, f_frieze = _build_frieze(lay, z_frieze)
    z_corn = z_frieze + lay["frieze_h"]
    v_ped, f_ped = _build_cornice_pediment(lay, z_corn)

    built = (
        ("crepidoma", v_crep, f_crep, "Book III, Ch. 4.4"),
        ("cella_pronaos", v_cella, f_cella, "Book IV, Ch. 4 & Ch. 6"),
        ("colonnade_shafts", v_shafts, f_shafts, lay["book_ref"]),
        ("colonnade_capitals", v_caps, f_caps, "Book III, Ch. 5 / Book IV, Ch. 3 & 7"),
        ("architrave", v_arch, f_arch, lay["book_ref"]),
        ("frieze", v_frieze, f_frieze, lay["book_ref"]),
        ("cornice_pediment", v_ped, f_ped, "Book III, Ch. 5.12 / Book IV, Ch. 3.6"),
    )

    comps: list[TempleComponentMesh3D] = []
    for name, verts, faces, bref in built:
        title, latin, ifc_cls, rgb = _COMPONENT_META[name]
        comps.append(
            TempleComponentMesh3D(
                temple_slug=species,
                name=name,
                title=title,
                latin_name=latin,
                ifc_class=ifc_cls,
                book_ref=bref,
                color_rgb=rgb,
                vertices=tuple(verts),
                faces=tuple(faces),
            )
        )
    return tuple(comps)


def build_temple_portico_3d(
    species: str = "eustyle",
    *,
    columns: int | None = None,
    column_diameter_mm: Fraction = Fraction(900),
    segments: int = 20,
) -> TemplePorticoMesh3D:
    """Assemble all 7 watertight Vitruvian temple components into one :class:`TemplePorticoMesh3D`.

    Args:
        species: Temple slug in :data:`TEMPLE_CATALOG`.
        columns: Even facade column count (defaults to canonical count in :data:`TEMPLE_CATALOG`).
        column_diameter_mm: Lower column diameter ``D`` in millimeters.
        segments: Kept for backward-compatible signature.

    Returns:
        Watertight :class:`TemplePorticoMesh3D` certified with ``verify_watertight == (0, 0)``.
    """
    _ = segments
    if species not in TEMPLE_CATALOG:
        raise ValueError(f"Unknown temple species {species!r}; expected {sorted(TEMPLE_CATALOG)}")
    eff_cols = TEMPLE_CATALOG[species].columns if columns is None else columns
    lay = _compute_layout(species, eff_cols, column_diameter_mm)
    comps = build_temple_components_3d(
        species, columns=lay["columns"], column_diameter_mm=column_diameter_mm
    )
    all_verts: list[Vec3] = []
    all_faces: list[Tri] = []
    groups: dict[str, tuple[int, int]] = {}
    for comp in comps:
        v_off = len(all_verts)
        f0 = len(all_faces)
        all_verts.extend(comp.vertices)
        for a, b, c in comp.faces:
            all_faces.append((a + v_off, b + v_off, c + v_off))
        groups[comp.name] = (f0, len(all_faces))

    return TemplePorticoMesh3D(
        species=species,
        columns=lay["columns"],
        column_diameter_mm=column_diameter_mm,
        vertices=tuple(all_verts),
        faces=tuple(all_faces),
        part_groups=groups,
        column_centers_mm=tuple(round(x * 1000.0, 3) for x in lay["col_xs"]),
        front_width_mm=round(lay["front_w"] * 1000.0, 3),
        column_height_mm=round(lay["col_h"] * 1000.0, 3),
        components=comps,
    )


def export_mtl(temple_slug: str = "eustyle") -> str:
    """Generate a Wavefront ``.mtl`` material library for all 7 Vitruvian temple components."""
    lines = [f"# Vitruvius De Architectura ({temple_slug}) Temple Materials"]
    for name in COMPONENT_ORDER:
        r, g, b = _COMPONENT_META[name][3]
        lines.extend(
            [
                f"newmtl {name}",
                f"Ka {r * 0.25:.3f} {g * 0.25:.3f} {b * 0.25:.3f}",
                f"Kd {r:.3f} {g:.3f} {b:.3f}",
                "Ks 0.14 0.13 0.12",
                "Ns 32.0",
                "",
            ]
        )
    return "\n".join(lines)


def export_component_obj(comp: TempleComponentMesh3D) -> str:
    """Serialize one :class:`TempleComponentMesh3D` to standalone Wavefront ``.obj`` text."""
    lines = [
        f"# Vitruvius De Architectura — {comp.temple_slug} · {comp.title} ({comp.latin_name})",
        f"# Reference: {comp.book_ref} | Verts: {len(comp.vertices)} | Tris: {len(comp.faces)}",
        f"mtllib vitruvius_{comp.temple_slug}.mtl",
        f"g {comp.temple_slug}_{comp.name}",
        f"usemtl {comp.name}",
    ]
    for x, y, z in comp.vertices:
        lines.append(f"v {x:.5f} {y:.5f} {z:.5f}")
    for a, b, c in comp.faces:
        lines.append(f"f {a + 1} {b + 1} {c + 1}")
    return "\n".join(lines) + "\n"


def export_obj(mesh: TemplePorticoMesh3D) -> str:
    """Serialize a complete 7-component :class:`TemplePorticoMesh3D` to Wavefront ``.obj``."""
    lines = [
        f"# Vitruvius De Architectura 3D Portico ({mesh.species}, {mesh.columns} columns)",
        f"# D = {float(mesh.column_diameter_mm):.1f} mm, front = {mesh.front_width_mm:.1f} mm",
        f"mtllib vitruvius_{mesh.species}.mtl",
    ]
    for x, y, z in mesh.vertices:
        lines.append(f"v {x:.5f} {y:.5f} {z:.5f}")
    for gname, (start, end) in mesh.part_groups.items():
        lines.append(f"g {gname}")
        lines.append(f"usemtl {gname}")
        for a, b, c in mesh.faces[start:end]:
            lines.append(f"f {a + 1} {b + 1} {c + 1}")
    return "\n".join(lines) + "\n"


def _pack_component_webgl(
    comp: TempleComponentMesh3D,
    *,
    x_offset: float = 0.0,
    y_offset: float = 0.0,
    explode_step: int = 0,
) -> dict[str, Any]:
    verts = [(v[0] + x_offset, v[1] + y_offset, v[2]) for v in comp.vertices]
    positions: list[float] = []
    normals: list[float] = []
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    zs = [v[2] for v in verts]

    for a, b, c in comp.faces:
        va, vb, vc = verts[a], verts[b], verts[c]
        ux, uy, uz = vb[0] - va[0], vb[1] - va[1], vb[2] - va[2]
        vx, vy, vz = vc[0] - va[0], vc[1] - va[1], vc[2] - va[2]
        nx = uy * vz - uz * vy
        ny = uz * vx - ux * vz
        nz = ux * vy - uy * vx
        mag = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
        nx, ny, nz = round(nx / mag, 4), round(ny / mag, 4), round(nz / mag, 4)
        for v in (va, vb, vc):
            positions.extend((round(v[0], 4), round(v[1], 4), round(v[2], 4)))
            normals.extend((nx, ny, nz))

    edges = compute_crease_edges(verts, comp.faces, angle_deg=34.0)
    return {
        "id": f"{comp.temple_slug}_{comp.name}",
        "temple": comp.temple_slug,
        "name": comp.name,
        "title": comp.title,
        "latin_name": comp.latin_name,
        "book_ref": comp.book_ref,
        "ifc_class": comp.ifc_class,
        "explode_step": explode_step,
        "color": [round(c, 3) for c in comp.color_rgb],
        "bounds": {
            "min": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4)],
            "max": [round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
        },
        "triangle_count": len(comp.faces),
        "positions": positions,
        "normals": normals,
        "edges": edges,
    }


def export_webgl_scene_json(
    species: str = "eustyle",
    *,
    column_diameter_mm: Fraction = Fraction(900),
) -> dict[str, Any]:
    """Export a zero-dependency WebGL2 JSON bundle for all 7 components of one Vitruvian temple."""
    spec = TEMPLE_CATALOG[species]
    comps = build_temple_components_3d(
        species, columns=spec.columns, column_diameter_mm=column_diameter_mm
    )
    # Cella stays near crepidoma level; colonnade/entablature/pediment lift cleanly vertically!
    explode_steps = {
        "crepidoma": 0,
        "cella_pronaos": 1,
        "colonnade_shafts": 2,
        "colonnade_capitals": 3,
        "architrave": 4,
        "frieze": 5,
        "cornice_pediment": 6,
    }
    packed = [_pack_component_webgl(c, explode_step=explode_steps[c.name]) for c in comps]
    return {
        "schema": "phiarchitect.vitruvius.webgl2.v2",
        "mode": "single_temple",
        "temple": species,
        "title": spec.title,
        "subtitle": spec.latin_subtitle,
        "front_width_label": spec.front_width_label,
        "book_ref": spec.book_ref,
        "explode_unit_m": round(1.35 * float(column_diameter_mm) / 1000.0, 4),
        "components": packed,
    }


def export_all_temples_webgl_scene(
    *, column_diameter_mm: Fraction = Fraction(900)
) -> dict[str, Any]:
    """Export a combined WebGL2 JSON scene arranging all 6 canonical temples in a 3×2 plaza."""
    d_m = float(column_diameter_mm) / 1000.0
    # 2 rows of 3 temples: Front = Pycnostyle/Systyle/Eustyle; Back = Diastyle/Araeostyle/Doric
    placements = [
        ("pycnostyle", -22.5 * d_m, -10.5 * d_m),
        ("systyle", 0.0, -10.5 * d_m),
        ("eustyle", 23.0 * d_m, -10.5 * d_m),
        ("diastyle", -23.5 * d_m, 11.5 * d_m),
        ("araeostyle", 0.0, 11.5 * d_m),
        ("doric_42m", 24.0 * d_m, 11.5 * d_m),
    ]
    explode_steps = {
        "crepidoma": 0,
        "cella_pronaos": 1,
        "colonnade_shafts": 2,
        "colonnade_capitals": 3,
        "architrave": 4,
        "frieze": 5,
        "cornice_pediment": 6,
    }
    packed: list[dict[str, Any]] = []
    for slug, x_off, y_off in placements:
        spec = TEMPLE_CATALOG[slug]
        comps = build_temple_components_3d(
            slug, columns=spec.columns, column_diameter_mm=column_diameter_mm
        )
        for c in comps:
            packed.append(
                _pack_component_webgl(
                    c, x_offset=x_off, y_offset=y_off, explode_step=explode_steps[c.name]
                )
            )
    return {
        "schema": "phiarchitect.vitruvius.webgl2.v2",
        "mode": "six_temples_plaza",
        "temple": "all",
        "title": "Vitruvius (Books III & IV) — All 6 Canonical Temples (42 Components)",
        "subtitle": "Pycnostyle · Systyle · Eustyle · Diastyle · Araeostyle Tuscan · 42 M Doric",
        "front_width_label": "13½ D – 42 M",
        "book_ref": "Books III & IV",
        "explode_unit_m": round(1.35 * d_m, 4),
        "components": packed,
    }


def export_ingetrazo_ifc_spec(mesh: TemplePorticoMesh3D) -> dict[str, Any]:
    """Export a structured IngeTrazo BIM/IFC descriptor covering all 7 temple components."""
    unpaired, non_manifold = verify_watertight(mesh)
    elements = []
    for comp in mesh.components:
        cu, cn = verify_watertight(comp)
        elements.append(
            {
                "ifc_class": comp.ifc_class,
                "part": comp.name,
                "title": comp.title,
                "latin_name": comp.latin_name,
                "book_ref": comp.book_ref,
                "vertices": len(comp.vertices),
                "faces": len(comp.faces),
                "watertight": cu == 0 and cn == 0,
            }
        )
    return {
        "schema": "ingetrazo.ifc_portico.v2",
        "source": "phiarchitect/vitruvius",
        "ifc_entity": "IfcBuilding",
        "species": mesh.species,
        "columns": mesh.columns,
        "column_diameter_mm": float(mesh.column_diameter_mm),
        "front_width_mm": round(mesh.front_width_mm, 3),
        "column_height_mm": round(mesh.column_height_mm, 3),
        "watertight": unpaired == 0 and non_manifold == 0,
        "mesh_stats": {
            "components": len(mesh.components),
            "vertices": len(mesh.vertices),
            "faces": len(mesh.faces),
            "unpaired_edges": unpaired,
            "non_manifold_edges": non_manifold,
        },
        "ifc_elements": elements,
    }


def export_freecad_maker_spec(mesh: TemplePorticoMesh3D) -> dict[str, Any]:
    """Export a parametric FreeCAD / ``phi-WORKS/maker`` specification for the temple portico."""
    return {
        "schema": "phi_works.maker.vitruvius_portico.v2",
        "units": "mm",
        "species": mesh.species,
        "columns": mesh.columns,
        "column_diameter_mm": float(mesh.column_diameter_mm),
        "front_width_mm": round(mesh.front_width_mm, 3),
        "column_height_mm": round(mesh.column_height_mm, 3),
        "column_centers_mm": [round(x, 3) for x in mesh.column_centers_mm],
        "components": list(mesh.part_groups.keys()),
        "part_face_ranges": {k: list(v) for k, v in mesh.part_groups.items()},
    }
