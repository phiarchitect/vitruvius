"""Unit, 42-component 3D watertightness, and Book Codex tests for ``phiarchitect.vitruvius``."""

from __future__ import annotations

import xml.etree.ElementTree as ET
from fractions import Fraction
from pathlib import Path

import pytest
from phiarchitect.vitruvius import (
    COMPONENT_ORDER,
    DORIC_TEMPLE_SPECS,
    EIGHT_WINDS,
    INTERCOLUMNIATION_SPECS,
    TEMPLE_CATALOG,
    assemble_edition,
    build_temple_components_3d,
    build_temple_portico_3d,
    column_upper_diameter_ratio,
    eustyle_front_width_diameters,
    export_all_temples_webgl_scene,
    export_component_obj,
    export_freecad_maker_spec,
    export_ingetrazo_ifc_spec,
    export_mtl,
    export_obj,
    export_webgl_scene_json,
    render_doric_temple_svg,
    render_intercolumniation_svg,
    verify_watertight,
)
from phiarchitect.vitruvius.app import run

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_eustyle_and_intercolumniation_ratios() -> None:
    """Verify Vitruvius Book III Ch. 3 exact Eustyle sums (11.5, 18, 24.5 D) and 5 species."""
    assert len(INTERCOLUMNIATION_SPECS) == 5
    assert eustyle_front_width_diameters(4) == Fraction(23, 2)
    assert eustyle_front_width_diameters(6) == Fraction(18, 1)
    assert eustyle_front_width_diameters(8) == Fraction(49, 2)
    assert INTERCOLUMNIATION_SPECS["pycnostyle"].clear_spacing_d == Fraction(3, 2)
    assert INTERCOLUMNIATION_SPECS["systyle"].clear_spacing_d == Fraction(2, 1)
    assert INTERCOLUMNIATION_SPECS["diastyle"].clear_spacing_d == Fraction(3, 1)
    with pytest.raises(ValueError):
        eustyle_front_width_diameters(5)


def test_column_diminution_and_wind_rose() -> None:
    """Verify Vitruvius Book III.3.12 shaft diminution table and Book I.6 Eight Winds."""
    assert column_upper_diameter_ratio(12) == Fraction(5, 6)
    assert column_upper_diameter_ratio(18) == Fraction(11, 13)
    assert column_upper_diameter_ratio(25) == Fraction(6, 7)
    assert column_upper_diameter_ratio(35) == Fraction(13, 15)
    assert column_upper_diameter_ratio(45) == Fraction(7, 8)
    assert len(EIGHT_WINDS) == 8
    assert EIGHT_WINDS[0].name_latin == "Septentrio"


def test_doric_triglyph_metope_identities() -> None:
    """Verify all four Book IV Ch. 3 Doric modular front sums (27, 42, 39/2, 59/2 M)."""
    assert len(DORIC_TEMPLE_SPECS) == 4
    expected = {
        "tetrastyle_diastyle": Fraction(27, 1),
        "hexastyle_diastyle": Fraction(42, 1),
        "tetrastyle_systyle": Fraction(39, 2),
        "hexastyle_systyle": Fraction(59, 2),
    }
    for slug, target in expected.items():
        spec = DORIC_TEMPLE_SPECS[slug]
        assert spec.front_modules == target
        assert spec.computed_front_modules == target
        assert spec.cycle_m == Fraction(5, 2)


def test_watertight_42_component_temples_and_exports() -> None:
    """Verify all 6 canonical temples (42 components) build strictly watertight 3D solids."""
    assert len(TEMPLE_CATALOG) == 6
    assert len(COMPONENT_ORDER) == 7

    total_components = 0
    for slug, tspec in TEMPLE_CATALOG.items():
        comps = build_temple_components_3d(
            slug, columns=tspec.columns, column_diameter_mm=Fraction(900)
        )
        assert tuple(c.name for c in comps) == COMPONENT_ORDER
        for comp in comps:
            assert verify_watertight(comp) == (0, 0), f"{slug}.{comp.name} not watertight"
            comp_obj = export_component_obj(comp)
            assert f"g {slug}_{comp.name}" in comp_obj
        total_components += len(comps)

        mesh = build_temple_portico_3d(slug, column_diameter_mm=Fraction(900))
        assert verify_watertight(mesh) == (0, 0)
        assert set(mesh.part_groups) == set(COMPONENT_ORDER)
        ifc = export_ingetrazo_ifc_spec(mesh)
        assert ifc["watertight"] is True
        assert ifc["schema"] == "ingetrazo.ifc_portico.v2"
        assert ifc["ifc_entity"] == "IfcBuilding"
        assert len(ifc["ifc_elements"]) == 7
        maker = export_freecad_maker_spec(mesh)
        assert maker["columns"] == tspec.columns
        assert maker["components"] == list(COMPONENT_ORDER)
        obj_txt = export_obj(mesh)
        assert "g crepidoma" in obj_txt and "g cornice_pediment" in obj_txt
        mtl_txt = export_mtl(slug)
        assert "newmtl frieze" in mtl_txt

    assert total_components == 42

    webgl = export_webgl_scene_json("doric_42m")
    assert webgl["schema"] == "phiarchitect.vitruvius.webgl2.v2"
    assert len(webgl["components"]) == 7
    plaza = export_all_temples_webgl_scene()
    assert plaza["mode"] == "six_temples_plaza"
    assert len(plaza["components"]) == 42


def test_svgs_and_cli() -> None:
    """Verify static .euclid-graphic SVGs (zero scripts) and CLI subcommands."""
    for svg in (render_intercolumniation_svg(), render_doric_temple_svg()):
        assert "<script" not in svg.lower()
        assert ET.fromstring(svg).tag.endswith("svg")
    assert run(["intercolumniation", "--json"]) == 0
    assert run(["doric", "--spec", "hexastyle_diastyle", "--json"]) == 0
    assert run(["portico", "--species", "eustyle", "--columns", "6", "--format", "ifc"]) == 0
    assert run(["portico", "--species", "doric_42m", "--format", "webgl"]) == 0


def test_codex_assembler_idempotent() -> None:
    """Verify Vitruvius Book Codex passes audit_edition_structure with zero drift."""
    res = assemble_edition(REPO_ROOT, write=False)
    assert res["ok"] is True, f"Audit failed: {res['audit']}"
    assert res["changed_count"] == 0, f"Drift detected: {res['changed_files']}"
