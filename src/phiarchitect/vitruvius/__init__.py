"""Marcus Vitruvius Pollio — *De Architectura* Digital Scriptorium Codex & 2D/3D Models."""

from __future__ import annotations

from .assemble import BOOK_DOCSRC, EDITION_SLUG, assemble_edition
from .models import (
    DORIC_TEMPLE_SPECS,
    EIGHT_WINDS,
    INTERCOLUMNIATION_SPECS,
    DoricTempleSpec,
    IntercolumniationSpec,
    TemplePorticoMesh3D,
    WindSector,
    build_temple_portico_3d,
    column_upper_diameter_ratio,
    eustyle_front_width_diameters,
    export_freecad_maker_spec,
    export_ingetrazo_ifc_spec,
    export_obj,
    render_doric_temple_svg,
    render_intercolumniation_svg,
    verify_watertight,
)

__version__ = "0.1.0"

__all__ = [
    "BOOK_DOCSRC",
    "DORIC_TEMPLE_SPECS",
    "EDITION_SLUG",
    "EIGHT_WINDS",
    "INTERCOLUMNIATION_SPECS",
    "DoricTempleSpec",
    "IntercolumniationSpec",
    "TemplePorticoMesh3D",
    "WindSector",
    "__version__",
    "assemble_edition",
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
