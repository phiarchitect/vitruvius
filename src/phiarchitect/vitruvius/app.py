"""Command-line interface for ``phiarchitect.vitruvius``."""

from __future__ import annotations

import argparse
import json
from fractions import Fraction
from pathlib import Path
from typing import Sequence

from .models import (
    DORIC_TEMPLE_SPECS,
    INTERCOLUMNIATION_SPECS,
    TEMPLE_CATALOG,
    build_temple_portico_3d,
    export_freecad_maker_spec,
    export_ingetrazo_ifc_spec,
    export_obj,
    export_webgl_scene_json,
    render_doric_temple_svg,
    render_intercolumniation_svg,
    verify_watertight,
)

__all__ = ["build_parser", "main", "run"]


def build_parser() -> argparse.ArgumentParser:
    """Construct the ``vitruvius`` CLI argument parser."""
    parser = argparse.ArgumentParser(
        prog="vitruvius",
        description="Marcus Vitruvius Pollio — De Architectura 2D/3D Proportion & Portico CLI.",
    )
    sub = parser.add_subparsers(dest="command")

    p_ic = sub.add_parser("intercolumniation", help="Inspect Vitruvius Book III intercolumniations")
    p_ic.add_argument("--species", choices=sorted(INTERCOLUMNIATION_SPECS), default=None)
    p_ic.add_argument("--json", action="store_true", help="Emit JSON output")

    p_dor = sub.add_parser("doric", help="Inspect Vitruvius Book IV Doric triglyph-metope modules")
    p_dor.add_argument("--spec", choices=sorted(DORIC_TEMPLE_SPECS), default="hexastyle_diastyle")
    p_dor.add_argument("--json", action="store_true", help="Emit JSON output")

    p_3d = sub.add_parser("portico", help="Build a watertight 3D Vitruvian temple portico")
    p_3d.add_argument("--species", choices=sorted(TEMPLE_CATALOG), default="eustyle")
    p_3d.add_argument("--columns", type=int, default=None, help="Even column count (4, 6, 8)")
    p_3d.add_argument("--diameter-mm", type=int, default=900, help="Lower column diameter in mm")
    p_3d.add_argument("--format", choices=("ifc", "freecad", "obj", "webgl"), default="ifc")

    p_svg = sub.add_parser("render-svg", help="Write Book III/IV .euclid-graphic SVG plates")
    p_svg.add_argument("--out-dir", default="docsrc/_static/images", help="Output directory")

    return parser


def run(argv: Sequence[str] | None = None) -> int:
    """Execute the ``vitruvius`` CLI and return a POSIX exit status code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "intercolumniation":
        items = (
            [INTERCOLUMNIATION_SPECS[args.species]]
            if args.species
            else list(INTERCOLUMNIATION_SPECS.values())
        )
        if args.json:
            print(json.dumps([s.to_dict() for s in items], indent=2))
        else:
            for s in items:
                print(
                    f"{s.name:12s} | clear={s.clear_spacing_d} D | "
                    f"center={s.central_spacing_d} D | H={s.column_height_d} D"
                )
        return 0

    if args.command == "doric":
        spec = DORIC_TEMPLE_SPECS[args.spec]
        if args.json:
            print(json.dumps(spec.to_dict(), indent=2))
        else:
            print(
                f"{spec.slug}: front={spec.front_modules} M, "
                f"col={spec.column_diameter_m}x{spec.column_height_m} M, "
                f"cycle={spec.cycle_m} M"
            )
        return 0

    if args.command == "portico":
        mesh = build_temple_portico_3d(
            args.species,
            columns=args.columns,
            column_diameter_mm=Fraction(args.diameter_mm),
        )
        unpaired, non_manifold = verify_watertight(mesh)
        if unpaired != 0 or non_manifold != 0:
            raise RuntimeError(f"Mesh failed watertight verification: {(unpaired, non_manifold)}")
        if args.format == "obj":
            print(export_obj(mesh), end="")
        elif args.format == "webgl":
            print(
                json.dumps(
                    export_webgl_scene_json(
                        args.species, column_diameter_mm=Fraction(args.diameter_mm)
                    )
                )
            )
        elif args.format == "freecad":
            print(json.dumps(export_freecad_maker_spec(mesh), indent=2))
        else:
            print(json.dumps(export_ingetrazo_ifc_spec(mesh), indent=2))
        return 0

    if args.command == "render-svg":
        out = Path(args.out_dir)
        out.mkdir(parents=True, exist_ok=True)
        (out / "vitruvius_intercolumniation.svg").write_text(
            render_intercolumniation_svg(), encoding="utf-8"
        )
        (out / "vitruvius_doric_temple.svg").write_text(
            render_doric_temple_svg(), encoding="utf-8"
        )
        print(f"Wrote Vitruvius SVG diagrams into {out}")
        return 0

    parser.print_help()
    return 0


def main() -> None:
    """Console script entry point."""
    raise SystemExit(run())
