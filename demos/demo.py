"""Demonstrate Vitruvius Books I, III & IV exact 2D proportion models and watertight 3D porticos."""

from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from phiarchitect.vitruvius import (
    DORIC_TEMPLE_SPECS,
    INTERCOLUMNIATION_SPECS,
    build_temple_portico_3d,
    eustyle_front_width_diameters,
    export_ingetrazo_ifc_spec,
    render_doric_temple_svg,
    render_intercolumniation_svg,
    verify_watertight,
)


def main() -> None:
    """Verify Vitruvian ratios, build watertight 3D porticos, and write .euclid-graphic SVGs."""
    print("=== Vitruvius Book III — Eustyle Exact Front Widths ===")
    for cols in (4, 6, 8):
        print(f"  {cols}-column Eustyle front = {eustyle_front_width_diameters(cols)} D")

    print("\n=== Vitruvius Book IV — Doric Modular Verification ===")
    for slug, spec in DORIC_TEMPLE_SPECS.items():
        assert spec.computed_front_modules == spec.front_modules
        print(f"  {slug:20s}: {spec.front_modules} M (cycle {spec.cycle_m} M)")

    print("\n=== Watertight 3D Porticos (IngeTrazo IFC) ===")
    for species in INTERCOLUMNIATION_SPECS:
        mesh = build_temple_portico_3d(species, columns=6, column_diameter_mm=Fraction(900))
        unpaired, non_manifold = verify_watertight(mesh)
        assert (unpaired, non_manifold) == (0, 0)
        ifc = export_ingetrazo_ifc_spec(mesh)
        print(
            f"  {species:11s}: {ifc['mesh_stats']['vertices']} verts, "
            f"{ifc['mesh_stats']['faces']} faces, watertight={ifc['watertight']}"
        )

    img_dir = Path(__file__).resolve().parents[1] / "docsrc" / "_static" / "images"
    img_dir.mkdir(parents=True, exist_ok=True)
    ic_svg = img_dir / "vitruvius_intercolumniation.svg"
    dor_svg = img_dir / "vitruvius_doric_temple.svg"
    ic_svg.write_text(render_intercolumniation_svg(), encoding="utf-8")
    dor_svg.write_text(render_doric_temple_svg(), encoding="utf-8")
    print(f"\nGenerated SVG diagrams:\n  {ic_svg}\n  {dor_svg}")


if __name__ == "__main__":
    main()
