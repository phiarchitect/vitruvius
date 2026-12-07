"""Executable 2D proportion and watertight 3D temple portico models for Vitruvius."""

from __future__ import annotations

from .intercolumniation import (
    DORIC_TEMPLE_SPECS,
    EIGHT_WINDS,
    INTERCOLUMNIATION_SPECS,
    DoricTempleSpec,
    IntercolumniationSpec,
    WindSector,
    column_upper_diameter_ratio,
    eustyle_front_width_diameters,
    render_doric_temple_svg,
    render_intercolumniation_svg,
)
from .temple_3d import (
    TemplePorticoMesh3D,
    build_temple_portico_3d,
    export_freecad_maker_spec,
    export_ingetrazo_ifc_spec,
    export_obj,
    verify_watertight,
)

__all__ = [
    "DORIC_TEMPLE_SPECS",
    "EIGHT_WINDS",
    "INTERCOLUMNIATION_SPECS",
    "DoricTempleSpec",
    "IntercolumniationSpec",
    "TemplePorticoMesh3D",
    "WindSector",
    "build_temple_portico_3d",
    "column_upper_diameter_ratio",
    "eustyle_front_width_diameters",
    "export_freecad_maker_spec",
    "export_ingetrazo_ifc_spec",
    "export_obj",
    "render_doric_temple_svg",
    "render_intercolumniation_svg",
    "verify_watertight",
]
