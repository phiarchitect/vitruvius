"""Build all Vitruvius Books I, III & IV 2D SVGs, 42 watertight 3D components, and 8 studio PNGs."""

from __future__ import annotations

import json
import sys
from fractions import Fraction
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from phiarchitect.vitruvius import (  # noqa: E402
    DORIC_TEMPLE_SPECS,
    TEMPLE_CATALOG,
    build_temple_portico_3d,
    eustyle_front_width_diameters,
    export_all_temples_webgl_scene,
    export_component_obj,
    export_freecad_maker_spec,
    export_ingetrazo_ifc_spec,
    export_mtl,
    export_obj,
    export_webgl_scene_json,
    render_all_3d_studio_plates,
    render_doric_temple_svg,
    render_intercolumniation_svg,
    verify_watertight,
)


def main() -> None:
    """Verify Vitruvian ratios and write all 2D/3D assets, WebGL2 JSONs, and studio 3D plates."""
    repo_root = Path(__file__).resolve().parents[1]
    img_dir = repo_root / "docsrc" / "_static" / "images"
    models_dir = repo_root / "docsrc" / "_static" / "models"
    assets_dir = repo_root / "docsrc" / "studies" / "assets"
    img_dir.mkdir(parents=True, exist_ok=True)
    models_dir.mkdir(parents=True, exist_ok=True)
    assets_dir.mkdir(parents=True, exist_ok=True)

    print("=== Vitruvius Book III — Eustyle Exact Front Widths ===")
    for cols in (4, 6, 8):
        print(f"  {cols}-column Eustyle front = {eustyle_front_width_diameters(cols)} D")

    print("\n=== Vitruvius Book IV — Doric Modular Verification ===")
    for slug, spec in DORIC_TEMPLE_SPECS.items():
        assert spec.computed_front_modules == spec.front_modules
        print(f"  {slug:20s}: {spec.front_modules} M (cycle {spec.cycle_m} M)")

    print("\n=== Watertight 3D Temples (6 Canonical Porticos × 7 Components = 42 Solids) ===")
    d_mm = Fraction(900)
    total_comps = 0
    total_tris = 0
    for slug, tspec in TEMPLE_CATALOG.items():
        mesh = build_temple_portico_3d(slug, columns=tspec.columns, column_diameter_mm=d_mm)
        assert verify_watertight(mesh) == (0, 0)
        for comp in mesh.components:
            assert verify_watertight(comp) == (0, 0)
        total_comps += len(mesh.components)
        total_tris += len(mesh.faces)

        # Full temple OBJ + MTL
        (models_dir / f"vitruvius_{slug}.obj").write_text(export_obj(mesh), encoding="utf-8")
        (models_dir / f"vitruvius_{slug}.mtl").write_text(export_mtl(slug), encoding="utf-8")

        # 7 standalone per-component OBJs
        comp_dir = models_dir / slug
        comp_dir.mkdir(parents=True, exist_ok=True)
        for comp in mesh.components:
            (comp_dir / f"{comp.name}.obj").write_text(
                export_component_obj(comp), encoding="utf-8"
            )

        # Per-temple WebGL2 JSON bundle
        webgl = export_webgl_scene_json(slug, column_diameter_mm=d_mm)
        (models_dir / f"vitruvius_{slug}_webgl.json").write_text(
            json.dumps(webgl, separators=(",", ":")), encoding="utf-8"
        )

        # IngeTrazo IFC & FreeCAD maker v2 JSON specs
        (assets_dir / f"vitruvius_{slug}_ingetrazo.json").write_text(
            json.dumps(export_ingetrazo_ifc_spec(mesh), indent=2), encoding="utf-8"
        )
        (assets_dir / f"vitruvius_{slug}_freecad.json").write_text(
            json.dumps(export_freecad_maker_spec(mesh), indent=2), encoding="utf-8"
        )
        print(
            f"  {slug:11s}: {len(mesh.components)} parts, "
            f"{len(mesh.faces):6d} tris, watertight=True"
        )

    # Combined 6-temple WebGL2 plaza scene
    plaza = export_all_temples_webgl_scene(column_diameter_mm=d_mm)
    plaza_path = models_dir / "vitruvius_all_temples_webgl.json"
    plaza_path.write_text(json.dumps(plaza, separators=(",", ":")), encoding="utf-8")
    print(
        f"  TOTAL: {total_comps} watertight components, {total_tris:,} tris · "
        f"plaza JSON = {plaza_path.stat().st_size / 1024 / 1024:.2f} MB"
    )

    # 2D .euclid-graphic SVGs
    (img_dir / "vitruvius_intercolumniation.svg").write_text(
        render_intercolumniation_svg(), encoding="utf-8"
    )
    (img_dir / "vitruvius_doric_temple.svg").write_text(
        render_doric_temple_svg(), encoding="utf-8"
    )

    # 8 Studio 3D PNG renders
    plates = render_all_3d_studio_plates(img_dir, column_diameter_mm=d_mm)
    print(f"\nRendered {len(plates)} studio 3D PNG plates into {img_dir}")
    for p in plates:
        print(f"  {p.name} ({p.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
