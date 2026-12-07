"""Exact rational 2D proportion models for Vitruvius *De Architectura* (Books I, III & IV).

Implements:

- **Book I, Ch. 6**: Eight-Wind / Sixteen-Sector Urban Wind Rose (*Solanus* through *Aquilo*).
- **Book III, Ch. 3**: Five Intercolumniation Species (*Pycnostyle*, *Systyle*, *Eustyle*,
  *Diastyle*, *Araeostyle*), exact Eustyle facade module sums (``11.5``, ``18``, ``24.5``),
  and height-dependent upper shaft diminution (*entasis* taper table).
- **Book IV, Ch. 3**: Doric Triglyph-Metope modular system (``1 M`` triglyph, ``3/2 M`` square
  metope, ``2 M`` column diameter, ``14 M`` height, ``27 M`` tetrastyle / ``42 M`` hexastyle).
- Static 5-layer dark-mode ``.euclid-graphic`` SVG renderers (zero ``<script>`` tags).
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from fractions import Fraction
from typing import Any
from xml.sax.saxutils import escape

__all__ = [
    "DORIC_TEMPLE_SPECS",
    "EIGHT_WINDS",
    "INTERCOLUMNIATION_SPECS",
    "DoricTempleSpec",
    "IntercolumniationSpec",
    "WindSector",
    "column_upper_diameter_ratio",
    "eustyle_front_width_diameters",
    "render_doric_temple_svg",
    "render_intercolumniation_svg",
]


@dataclass(frozen=True, slots=True)
class IntercolumniationSpec:
    """Exact Vitruvian Book III Ch. 3 intercolumniation species in column diameters (D)."""

    slug: str
    name: str
    greek_meaning: str
    clear_spacing_d: Fraction
    central_spacing_d: Fraction
    column_height_d: Fraction
    architrave_material: str
    book_ref: str

    @property
    def axial_spacing_d(self) -> Fraction:
        """Center-to-center bay spacing (``1 D + clear_spacing_d``)."""
        return Fraction(1) + self.clear_spacing_d

    @property
    def central_axial_spacing_d(self) -> Fraction:
        """Center-to-center central bay spacing (``1 D + central_spacing_d``)."""
        return Fraction(1) + self.central_spacing_d

    def front_width_diameters(self, columns: int) -> Fraction:
        """Exact total stylobate front width measured across outer column faces in diameters.

        Args:
            columns: Number of facade columns (even integer >= 4, e.g. 4, 6, or 8).

        Returns:
            Exact :class:`fractions.Fraction` width in column diameters ``D``.
        """
        if columns < 4 or columns % 2 != 0:
            raise ValueError(
                f"Vitruvian temple facades require an even column count >= 4, got {columns}"
            )
        side_bays = columns - 2
        return Fraction(columns) + side_bays * self.clear_spacing_d + self.central_spacing_d

    def to_dict(self) -> dict[str, Any]:
        """Serialize ratios as exact strings and floats."""
        data = asdict(self)
        for key in ("clear_spacing_d", "central_spacing_d", "column_height_d"):
            val = getattr(self, key)
            data[key] = str(val)
            data[f"{key}_float"] = float(val)
        data["axial_spacing_d"] = str(self.axial_spacing_d)
        return data


INTERCOLUMNIATION_SPECS: dict[str, IntercolumniationSpec] = {
    "pycnostyle": IntercolumniationSpec(
        slug="pycnostyle",
        name="Pycnostyle",
        greek_meaning="Close-set (1½ D clear)",
        clear_spacing_d=Fraction(3, 2),
        central_spacing_d=Fraction(3, 2),
        column_height_d=Fraction(10, 1),
        architrave_material="Stone / Marble",
        book_ref="Book III, Ch. 3.2 & 3.10",
    ),
    "systyle": IntercolumniationSpec(
        slug="systyle",
        name="Systyle",
        greek_meaning="Close (2 D clear)",
        clear_spacing_d=Fraction(2, 1),
        central_spacing_d=Fraction(2, 1),
        column_height_d=Fraction(19, 2),
        architrave_material="Stone / Marble",
        book_ref="Book III, Ch. 3.2 & 3.10",
    ),
    "eustyle": IntercolumniationSpec(
        slug="eustyle",
        name="Eustyle",
        greek_meaning="Best-proportioned (2¼ D side, 3 D center — Hermogenes)",
        clear_spacing_d=Fraction(9, 4),
        central_spacing_d=Fraction(3, 1),
        column_height_d=Fraction(19, 2),
        architrave_material="Stone / Marble",
        book_ref="Book III, Ch. 3.6–3.10",
    ),
    "diastyle": IntercolumniationSpec(
        slug="diastyle",
        name="Diastyle",
        greek_meaning="Wide-set (3 D clear)",
        clear_spacing_d=Fraction(3, 1),
        central_spacing_d=Fraction(3, 1),
        column_height_d=Fraction(17, 2),
        architrave_material="Stone (risk of architrave fracture)",
        book_ref="Book III, Ch. 3.4 & 3.10",
    ),
    "araeostyle": IntercolumniationSpec(
        slug="araeostyle",
        name="Araeostyle",
        greek_meaning="Far-apart (> 3 D clear, modeled at 3½ D)",
        clear_spacing_d=Fraction(7, 2),
        central_spacing_d=Fraction(7, 2),
        column_height_d=Fraction(8, 1),
        architrave_material="Timber beams (continuous wood architraves)",
        book_ref="Book III, Ch. 3.5 & 3.10",
    ),
}


def eustyle_front_width_diameters(columns: int) -> Fraction:
    """Return Vitruvius Book III Ch. 3.7 exact Eustyle front width in diameters.

    Verifies Vitruvius's explicit rules:

    - Tetrastyle (4 columns): ``23/2 D`` (``11.5`` parts)
    - Hexastyle (6 columns): ``18 D`` (``18`` parts)
    - Octastyle (8 columns): ``49/2 D`` (``24.5`` parts)

    Args:
        columns: Even column count (4, 6, 8, ...).

    Returns:
        Exact total front width in lower column diameters.
    """
    return INTERCOLUMNIATION_SPECS["eustyle"].front_width_diameters(columns)


def column_upper_diameter_ratio(height_ft: Fraction | int | float) -> Fraction:
    """Return Vitruvius Book III Ch. 3.12 exact upper-to-lower column diameter ratio.

    Args:
        height_ft: Column shaft height in Roman feet.

    Returns:
        Exact rational ratio ``D_top / D_base`` governing optical diminution.
    """
    h = Fraction(height_ft)
    if h <= 15:
        return Fraction(5, 6)
    if h <= 20:
        return Fraction(11, 13)
    if h <= 30:
        return Fraction(6, 7)
    if h <= 40:
        return Fraction(13, 15)
    return Fraction(7, 8)


@dataclass(frozen=True, slots=True)
class DoricTempleSpec:
    """Vitruvius Book IV Ch. 3 Doric temple modular dimensions in half-diameters (M = D/2)."""

    slug: str
    columns: int
    front_modules: Fraction
    column_diameter_m: Fraction
    column_height_m: Fraction
    architrave_height_m: Fraction
    triglyph_width_m: Fraction
    triglyph_height_m: Fraction
    metope_width_m: Fraction
    cornice_height_m: Fraction
    side_bay_axial_m: Fraction
    central_bay_axial_m: Fraction

    @property
    def entablature_height_m(self) -> Fraction:
        """Combined height of architrave + triglyph frieze + cornice in modules ``M``."""
        return self.architrave_height_m + self.triglyph_height_m + self.cornice_height_m

    @property
    def cycle_m(self) -> Fraction:
        """One triglyph + one square metope period (``1 M + 3/2 M = 5/2 M``)."""
        return self.triglyph_width_m + self.metope_width_m

    @property
    def computed_front_modules(self) -> Fraction:
        """Verify Vitruvius IV.3 identity: ``(N-2)*side + center + 2 M == front_modules``."""
        return (
            (self.columns - 2) * self.side_bay_axial_m
            + self.central_bay_axial_m
            + self.column_diameter_m
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize all exact Doric module dimensions."""
        return {
            "slug": self.slug,
            "columns": self.columns,
            "front_modules": str(self.front_modules),
            "column_diameter_m": str(self.column_diameter_m),
            "column_height_m": str(self.column_height_m),
            "entablature_height_m": str(self.entablature_height_m),
            "triglyph_width_m": str(self.triglyph_width_m),
            "triglyph_height_m": str(self.triglyph_height_m),
            "metope_width_m": str(self.metope_width_m),
            "cycle_m": str(self.cycle_m),
            "side_bay_axial_m": str(self.side_bay_axial_m),
            "central_bay_axial_m": str(self.central_bay_axial_m),
        }


# Vision-verified from Morgan (1914) folios 0084-0087 (Vitruvius Book IV, Ch. 3.3-3.8):
# M = D/2 (half lower column diameter); cycle = 1 M triglyph + 3/2 M square metope = 5/2 M.
# Diastyle: side = 3 cycles (15/2 M), center = 4 cycles (10 M) -> 27 M (4-col), 42 M (6-col).
# Systyle: side = 2 cycles (5 M), center = 3 cycles (15/2 M) -> 39/2 M (4-col), 59/2 M (6-col).
DORIC_TEMPLE_SPECS: dict[str, DoricTempleSpec] = {
    "tetrastyle_diastyle": DoricTempleSpec(
        slug="tetrastyle_diastyle",
        columns=4,
        front_modules=Fraction(27, 1),
        column_diameter_m=Fraction(2, 1),
        column_height_m=Fraction(14, 1),
        architrave_height_m=Fraction(1, 1),
        triglyph_width_m=Fraction(1, 1),
        triglyph_height_m=Fraction(3, 2),
        metope_width_m=Fraction(3, 2),
        cornice_height_m=Fraction(1, 2),
        side_bay_axial_m=Fraction(15, 2),
        central_bay_axial_m=Fraction(10, 1),
    ),
    "hexastyle_diastyle": DoricTempleSpec(
        slug="hexastyle_diastyle",
        columns=6,
        front_modules=Fraction(42, 1),
        column_diameter_m=Fraction(2, 1),
        column_height_m=Fraction(14, 1),
        architrave_height_m=Fraction(1, 1),
        triglyph_width_m=Fraction(1, 1),
        triglyph_height_m=Fraction(3, 2),
        metope_width_m=Fraction(3, 2),
        cornice_height_m=Fraction(1, 2),
        side_bay_axial_m=Fraction(15, 2),
        central_bay_axial_m=Fraction(10, 1),
    ),
    "tetrastyle_systyle": DoricTempleSpec(
        slug="tetrastyle_systyle",
        columns=4,
        front_modules=Fraction(39, 2),
        column_diameter_m=Fraction(2, 1),
        column_height_m=Fraction(14, 1),
        architrave_height_m=Fraction(1, 1),
        triglyph_width_m=Fraction(1, 1),
        triglyph_height_m=Fraction(3, 2),
        metope_width_m=Fraction(3, 2),
        cornice_height_m=Fraction(1, 2),
        side_bay_axial_m=Fraction(5, 1),
        central_bay_axial_m=Fraction(15, 2),
    ),
    "hexastyle_systyle": DoricTempleSpec(
        slug="hexastyle_systyle",
        columns=6,
        front_modules=Fraction(59, 2),
        column_diameter_m=Fraction(2, 1),
        column_height_m=Fraction(14, 1),
        architrave_height_m=Fraction(1, 1),
        triglyph_width_m=Fraction(1, 1),
        triglyph_height_m=Fraction(3, 2),
        metope_width_m=Fraction(3, 2),
        cornice_height_m=Fraction(1, 2),
        side_bay_axial_m=Fraction(5, 1),
        central_bay_axial_m=Fraction(15, 2),
    ),
}


@dataclass(frozen=True, slots=True)
class WindSector:
    """One of the eight principal winds in Vitruvius Book I, Ch. 6 (45° octants)."""

    name_latin: str
    direction_deg: int
    cardinal: str
    street_offset_deg: float


EIGHT_WINDS: tuple[WindSector, ...] = (
    WindSector("Septentrio", 0, "N", 22.5),
    WindSector("Aquilo", 45, "NE", 67.5),
    WindSector("Solanus", 90, "E", 112.5),
    WindSector("Eurus", 135, "SE", 157.5),
    WindSector("Auster", 180, "S", 202.5),
    WindSector("Africus", 225, "SW", 247.5),
    WindSector("Favonius", 270, "W", 292.5),
    WindSector("Caurus", 315, "NW", 337.5),
)


def _fmt_frac(val: Fraction) -> str:
    if val.denominator == 1:
        return f"{val.numerator}"
    whole, rem = divmod(val.numerator, val.denominator)
    if whole == 0:
        return f"{rem}/{val.denominator}"
    return f"{whole} {rem}/{val.denominator}"


def render_intercolumniation_svg(width: int = 960, height: int = 470) -> str:
    """Render a 5-layer dark-mode ``.euclid-graphic`` SVG of Vitruvius's Five Intercolumniations.

    Compares *Pycnostyle* (1½ D), *Systyle* (2 D), *Eustyle* (2¼ D side / 3 D center),
    *Diastyle* (3 D), and *Araeostyle* (3½ D) at exact column-diameter scale.

    Args:
        width: SVG viewBox width.
        height: SVG viewBox height.

    Returns:
        Valid static XML SVG string with zero ``<script>`` tags.
    """
    palette = {
        "pycnostyle": "#67e8f9",
        "systyle": "#a78bfa",
        "eustyle": "#f59e0b",
        "diastyle": "#34d399",
        "araeostyle": "#f472b6",
    }
    order_keys = ("pycnostyle", "systyle", "eustyle", "diastyle", "araeostyle")
    d_px = 14.0  # 1 lower column diameter = 14 px
    row_h = 74.0
    start_y = 92.0

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" class="euclid-graphic" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="Vitruvius Book III Five Species of Intercolumniation">',
        "  <style>",
        "    .bg { fill: #0b0e14; }",
        "    .grid { stroke: #1e293b; stroke-width: 1; stroke-dasharray: 3 5; }",
        "    .stylobate { fill: #1e293b; stroke: #475569; stroke-width: 1.2; }",
        "    .col { fill: #131a26; stroke-width: 1.6; }",
        "    .beam { fill: none; stroke-width: 2; }",
        "    .dim { stroke: #94a3b8; stroke-width: 1; stroke-dasharray: 3 3; }",
        "    .title { fill: #f8fafc; font: 700 17px ui-sans-serif, system-ui, sans-serif; }",
        "    .sub { fill: #94a3b8; font: 400 11.5px ui-sans-serif, system-ui, sans-serif; }",
        "    .name { font: 700 13px ui-sans-serif, system-ui, sans-serif; }",
        "    .meta { fill: #cbd5e1; font: 500 10.5px ui-monospace, SFMono-Regular, monospace; }",
        "  </style>",
        # Layer 1: Backdrop
        '  <g id="layer-backdrop">'
        f'<rect class="bg" x="0" y="0" width="{width}" height="{height}"/></g>',
        # Layer 2: Horizontal baselines
        '  <g id="layer-grid">',
    ]
    for i in range(5):
        y_base = start_y + i * row_h + 52.0
        lines.append(
            f'    <line class="grid" x1="36" y1="{y_base:.1f}" '
            f'x2="{width - 36}" y2="{y_base:.1f}"/>'
        )
    lines.append("  </g>")

    # Layer 3: Column elevation schematics (4-column tetrastyle comparison per species)
    lines.append('  <g id="layer-columns">')
    for i, key in enumerate(order_keys):
        spec = INTERCOLUMNIATION_SPECS[key]
        color = palette[key]
        y_base = start_y + i * row_h + 52.0
        col_h = float(spec.column_height_d) * 4.2  # proportional shaft bar
        y_top = y_base - col_h
        x_cur = 250.0
        # Draw 4 columns (left bay, central bay, right bay)
        bays = (spec.clear_spacing_d, spec.central_spacing_d, spec.clear_spacing_d)
        xs: list[float] = []
        for idx in range(4):
            xs.append(x_cur)
            taper = d_px * 0.14
            pts = (
                f"{x_cur:.1f},{y_base:.1f} {x_cur + d_px:.1f},{y_base:.1f} "
                f"{x_cur + d_px - taper:.1f},{y_top:.1f} {x_cur + taper:.1f},{y_top:.1f}"
            )
            lines.append(f'    <polygon class="col" points="{pts}" stroke="{color}"/>')
            if idx < 3:
                x_cur += d_px + float(bays[idx]) * d_px
        x_end = xs[-1] + d_px
        # Stylobate & architrave beam
        lines.append(
            f'    <rect class="stylobate" x="{xs[0] - 8:.1f}" y="{y_base:.1f}" '
            f'width="{x_end - xs[0] + 16:.1f}" height="6"/>'
        )
        lines.append(
            f'    <line class="beam" x1="{xs[0] - 6:.1f}" y1="{y_top - 4:.1f}" '
            f'x2="{x_end + 6:.1f}" y2="{y_top - 4:.1f}" stroke="{color}"/>'
        )
    lines.append("  </g>")

    # Layer 4: Exact ratio markers
    lines.append('  <g id="layer-dimensions">')
    for i, key in enumerate(order_keys):
        spec = INTERCOLUMNIATION_SPECS[key]
        color = palette[key]
        y_mid = start_y + i * row_h + 26.0
        # Central bay callout bracket
        x_bay0 = 250.0 + d_px + float(spec.clear_spacing_d) * d_px + d_px
        x_bay1 = x_bay0 + float(spec.central_spacing_d) * d_px
        lines.append(
            f'    <line class="dim" x1="{x_bay0 + 2:.1f}" y1="{y_mid:.1f}" '
            f'x2="{x_bay1 - 2:.1f}" y2="{y_mid:.1f}"/>'
        )
        lines.append(f'    <circle cx="{x_bay0 + 2:.1f}" cy="{y_mid:.1f}" r="2.2" fill="{color}"/>')
        lines.append(f'    <circle cx="{x_bay1 - 2:.1f}" cy="{y_mid:.1f}" r="2.2" fill="{color}"/>')
    lines.append("  </g>")

    # Layer 5: Typography
    lines.append('  <g id="layer-labels">')
    lines.append(
        '    <text class="title" x="36" y="34">Vitruvius — Book III, Ch. 3: '
        "The Five Species of Intercolumniation</text>"
    )
    lines.append(
        '    <text class="sub" x="36" y="54">Exact rational column-diameter (D) ratios '
        "governing spacing, shaft slenderness (H/D), and Eustyle 3 D central bay</text>"
    )
    for i, key in enumerate(order_keys):
        spec = INTERCOLUMNIATION_SPECS[key]
        color = palette[key]
        y_txt = start_y + i * row_h + 24.0
        w4 = _fmt_frac(spec.front_width_diameters(4))
        w6 = _fmt_frac(spec.front_width_diameters(6))
        lines.append(
            f'    <text class="name" x="36" y="{y_txt:.1f}" fill="{color}">'
            f"{escape(spec.name)}</text>"
        )
        center_note = (
            f" (center {_fmt_frac(spec.central_spacing_d)} D)"
            if spec.central_spacing_d != spec.clear_spacing_d
            else ""
        )
        lines.append(
            f'    <text class="meta" x="36" y="{y_txt + 16:.1f}">'
            f"Clear: {_fmt_frac(spec.clear_spacing_d)} D{center_note}</text>"
        )
        lines.append(
            f'    <text class="meta" x="36" y="{y_txt + 31:.1f}">'
            f"H = {_fmt_frac(spec.column_height_d)} D</text>"
        )
        lines.append(
            f'    <text class="meta" x="620" y="{y_txt + 8:.1f}">'
            f"4-col front = {w4} D · 6-col = {w6} D</text>"
        )
        lines.append(
            f'    <text class="sub" x="620" y="{y_txt + 25:.1f}">'
            f"{escape(spec.architrave_material)}</text>"
        )
    lines.append("  </g>")
    lines.append("</svg>\n")
    return "\n".join(lines)


def render_doric_temple_svg(
    spec_key: str = "hexastyle_diastyle", width: int = 960, height: int = 480
) -> str:
    """Render a 5-layer dark-mode ``.euclid-graphic`` Doric facade elevation from Book IV Ch. 3.

    Draws the exact Vitruvian Doric modular elevation (stylobate, tapered 14 M columns,
    1 M architrave, alternating 1 M triglyphs and 3/2 M square metopes, cornice, and
    triangular pediment with exact 1/8 tympanum pitch).

    Args:
        spec_key: Key in :data:`DORIC_TEMPLE_SPECS`.
        width: SVG viewBox width.
        height: SVG viewBox height.

    Returns:
        Valid static XML SVG string with zero ``<script>`` tags.
    """
    spec = DORIC_TEMPLE_SPECS[spec_key]
    front_m = float(spec.front_modules)
    scale = 17.5  # px per module M
    total_w = front_m * scale
    x0 = (width - total_w) / 2.0
    y_stylo = 418.0
    col_h = float(spec.column_height_m) * scale
    y_arch_bot = y_stylo - col_h
    arch_h = float(spec.architrave_height_m) * scale
    y_frieze_bot = y_arch_bot - arch_h
    frieze_h = float(spec.triglyph_height_m) * scale
    y_corn_bot = y_frieze_bot - frieze_h
    corn_h = float(spec.cornice_height_m) * scale
    y_ped_base = y_corn_bot - corn_h
    ped_h = total_w / 9.0  # Vitruvius III.5.12 pediment tympanum = 1/9 corona span
    y_apex = y_ped_base - ped_h

    # Column centers along front_modules
    bays = [float(spec.side_bay_axial_m)] * (spec.columns - 1)
    if spec.columns >= 4 and spec.central_bay_axial_m != spec.side_bay_axial_m:
        bays[(spec.columns - 1) // 2] = float(spec.central_bay_axial_m)
    span_axes = sum(bays)
    margin_m = (front_m - span_axes) / 2.0
    col_xs: list[float] = []
    acc = margin_m
    for idx in range(spec.columns):
        col_xs.append(x0 + acc * scale)
        if idx < len(bays):
            acc += bays[idx]

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" class="euclid-graphic" '
        f'viewBox="0 0 {width} {height}" width="{width}" height="{height}" '
        f'role="img" aria-label="Vitruvius Book IV Doric Temple Modular Elevation">',
        "  <style>",
        "    .bg { fill: #0b0e14; }",
        "    .axis { stroke: #1e293b; stroke-width: 1; stroke-dasharray: 4 5; }",
        "    .stone { fill: #131a26; stroke: #67e8f9; stroke-width: 1.5; }",
        "    .triglyph { fill: #f59e0b; fill-opacity: 0.28; stroke: #f59e0b; stroke-width: 1.3; }",
        "    .metope { fill: #131a26; stroke: #334155; stroke-width: 1; }",
        "    .ped { fill: #111827; stroke: #a78bfa; stroke-width: 1.8; }",
        "    .title { fill: #f8fafc; font: 700 17px ui-sans-serif, system-ui, sans-serif; }",
        "    .sub { fill: #94a3b8; font: 400 11.5px ui-sans-serif, system-ui, sans-serif; }",
        "    .meta { fill: #cbd5e1; font: 600 10.5px ui-monospace, SFMono-Regular, monospace; }",
        "  </style>",
        # Layer 1: Backdrop
        '  <g id="layer-backdrop">'
        f'<rect class="bg" x="0" y="0" width="{width}" height="{height}"/></g>',
        # Layer 2: Column axes
        '  <g id="layer-axes">',
    ]
    for cx in col_xs:
        lines.append(
            f'    <line class="axis" x1="{cx:.1f}" y1="{y_ped_base - 8:.1f}" '
            f'x2="{cx:.1f}" y2="{y_stylo + 28:.1f}"/>'
        )
    lines.append("  </g>")

    # Layer 3: Crepidoma, Columns, Architrave, Frieze (Triglyphs/Metopes), Cornice, Pediment
    lines.append('  <g id="layer-elevation">')
    # 3-stepped crepidoma
    for step in range(3):
        pad = step * 10.0
        sy = y_stylo + step * 7.0
        lines.append(
            f'    <rect class="stone" x="{x0 - pad:.1f}" y="{sy:.1f}" '
            f'width="{total_w + 2 * pad:.1f}" height="7"/>'
        )
    # Tapered Doric columns (base 2 M, top 5/3 M, echinus+abacus cap)
    half_bot = float(spec.column_diameter_m) * 0.5 * scale
    half_top = half_bot * (5.0 / 6.0)
    cap_h = scale  # 1 M capital
    for cx in col_xs:
        y_cap = y_arch_bot + cap_h
        pts = (
            f"{cx - half_bot:.1f},{y_stylo:.1f} {cx + half_bot:.1f},{y_stylo:.1f} "
            f"{cx + half_top:.1f},{y_cap:.1f} {cx - half_top:.1f},{y_cap:.1f}"
        )
        lines.append(f'    <polygon class="stone" points="{pts}"/>')
        lines.append(
            f'    <rect class="stone" x="{cx - half_bot * 1.08:.1f}" y="{y_arch_bot:.1f}" '
            f'width="{half_bot * 2.16:.1f}" height="{cap_h:.1f}"/>'
        )
    # Architrave
    lines.append(
        f'    <rect class="stone" x="{x0:.1f}" y="{y_frieze_bot:.1f}" '
        f'width="{total_w:.1f}" height="{arch_h:.1f}"/>'
    )
    # Frieze strip + alternating 1 M triglyphs & 3/2 M square metopes
    lines.append(
        f'    <rect class="metope" x="{x0:.1f}" y="{y_corn_bot:.1f}" '
        f'width="{total_w:.1f}" height="{frieze_h:.1f}"/>'
    )
    tw = float(spec.triglyph_width_m) * scale
    cycle_px = float(spec.cycle_m) * scale
    n_trig = int(math.floor((total_w - tw) / cycle_px)) + 1
    trig_start = x0 + (total_w - ((n_trig - 1) * cycle_px + tw)) / 2.0
    for k in range(n_trig):
        tx = trig_start + k * cycle_px
        lines.append(
            f'    <rect class="triglyph" x="{tx:.1f}" y="{y_corn_bot:.1f}" '
            f'width="{tw:.1f}" height="{frieze_h:.1f}"/>'
        )
        # Vertical glyph channels
        for ch in (0.33, 0.67):
            gx = tx + tw * ch
            lines.append(
                f'    <line x1="{gx:.1f}" y1="{y_corn_bot + 2:.1f}" '
                f'x2="{gx:.1f}" y2="{y_frieze_bot - 2:.1f}" stroke="#f59e0b" stroke-width="0.9"/>'
            )
    # Cornice + Pediment
    lines.append(
        f'    <rect class="stone" x="{x0 - 8:.1f}" y="{y_ped_base:.1f}" '
        f'width="{total_w + 16:.1f}" height="{corn_h:.1f}"/>'
    )
    ped_pts = (
        f"{x0 - 10:.1f},{y_ped_base:.1f} {x0 + total_w + 10:.1f},{y_ped_base:.1f} "
        f"{width / 2.0:.1f},{y_apex:.1f}"
    )
    lines.append(f'    <polygon class="ped" points="{ped_pts}"/>')
    lines.append("  </g>")

    # Layer 4: Datum callout dots
    lines.append('  <g id="layer-markers">')
    lines.append(f'    <circle cx="{width / 2.0:.1f}" cy="{y_apex:.1f}" r="3.5" fill="#a78bfa"/>')
    lines.append(f'    <circle cx="{col_xs[0]:.1f}" cy="{y_stylo:.1f}" r="3.5" fill="#67e8f9"/>')
    lines.append(f'    <circle cx="{col_xs[-1]:.1f}" cy="{y_stylo:.1f}" r="3.5" fill="#67e8f9"/>')
    lines.append("  </g>")

    # Layer 5: Labels
    lines.append('  <g id="layer-labels">')
    lines.append(
        f'    <text class="title" x="36" y="34">Vitruvius — Book IV, Ch. 3: '
        f'Doric Temple Modular Elevation ({spec.columns}-Column · {int(front_m)} M)</text>'
    )
    lines.append(
        '    <text class="sub" x="36" y="53">Module M = D/2 · Column = 2 M × 14 M · '
        'Triglyph = 1 M × 1½ M · Square Metope = 1½ M × 1½ M · Pediment = 1/9 span</text>'
    )
    lines.append(
        f'    <text class="meta" x="{width / 2.0:.1f}" y="{y_stylo + 44:.1f}" text-anchor="middle">'
        f"Front Width = {int(front_m)} M · {n_trig} Triglyphs · {n_trig - 1} Square Metopes "
        f"(Cycle = 5/2 M)</text>"
    )
    lines.append("  </g>")
    lines.append("</svg>\n")
    return "\n".join(lines)
