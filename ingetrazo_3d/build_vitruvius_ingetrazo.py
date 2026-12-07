"""Build native IngeTrazo 0.6.0 ``.igz`` 3D project for all 6 Vitruvian Temples (42 components).

Run with IngeTrazo's Python environment::

    /home/phi/PROJECTS/phi-WORKS/ingetrazo/.venv/bin/python \
        ingetrazo_3d/build_vitruvius_ingetrazo.py
"""

from __future__ import annotations

import os
import shutil
import sys
from fractions import Fraction
from pathlib import Path

INGETRAZO_ROOT = Path("/home/phi/PROJECTS/phi-WORKS/ingetrazo")
REPO_ROOT = Path(__file__).resolve().parents[1]
for _p in (INGETRAZO_ROOT, REPO_ROOT / "src"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from phiarchitect.vitruvius.models import (  # noqa: E402
    TEMPLE_CATALOG,
    build_temple_components_3d,
)


def _add_component_to_scene(
    scene: object,
    comp: object,
    *,
    x_offset: float,
    y_offset: float,
    layer_name: str,
) -> None:
    from core.group import Group
    from core.mesh import Mesh
    from PySide6.QtGui import QVector3D

    m = Mesh()
    for a, b, c in comp.faces:
        va = comp.vertices[a]
        vb = comp.vertices[b]
        vc = comp.vertices[c]
        pts = [
            QVector3D(va[0] + x_offset, va[1] + y_offset, va[2]),
            QVector3D(vb[0] + x_offset, vb[1] + y_offset, vb[2]),
            QVector3D(vc[0] + x_offset, vc[1] + y_offset, vc[2]),
        ]
        f = m.add_face(pts)
        if f is not None:
            r, g, b_col = comp.color_rgb
            f.attrs["color"] = (r, g, b_col, 1.0)
    grp = Group(m, name=f"{comp.temple_slug} · {comp.title}")
    grp.layer = layer_name
    grp.material = {"color": comp.color_rgb, "opacity": 1.0}
    scene.groups.append(grp)


def main() -> None:
    """Generate native ``vitruvius_temples.igz`` containing all 6 temples (42 components)."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from core.layers import Layer
    from core.scene import Scene
    from formats.igz import save_scene
    from PySide6.QtWidgets import QApplication

    _app = QApplication.instance() or QApplication(sys.argv)
    out_dir = REPO_ROOT / "ingetrazo_3d"
    out_dir.mkdir(parents=True, exist_ok=True)

    d_mm = Fraction(900)
    d_m = float(d_mm) / 1000.0
    placements = [
        ("pycnostyle", -22.5 * d_m, -10.5 * d_m),
        ("systyle", 0.0, -10.5 * d_m),
        ("eustyle", 23.0 * d_m, -10.5 * d_m),
        ("diastyle", -23.5 * d_m, 11.5 * d_m),
        ("araeostyle", 0.0, 11.5 * d_m),
        ("doric_42m", 24.0 * d_m, 11.5 * d_m),
    ]

    scene = Scene()
    scene.clear()
    for idx, (slug, x_off, y_off) in enumerate(placements):
        spec = TEMPLE_CATALOG[slug]
        layer_name = f"{idx + 1}_{slug}"
        scene.layers.append(Layer(layer_name))
        for comp in build_temple_components_3d(
            slug, columns=spec.columns, column_diameter_mm=d_mm
        ):
            _add_component_to_scene(
                scene, comp, x_offset=x_off, y_offset=y_off, layer_name=layer_name
            )

    scene.version += 1
    igz_path = out_dir / "vitruvius_temples.igz"
    save_scene(scene, igz_path)

    static_models = REPO_ROOT / "docsrc" / "_static" / "models"
    static_models.mkdir(parents=True, exist_ok=True)
    shutil.copy2(igz_path, static_models / "vitruvius_temples.igz")

    total_faces = sum(len(g.mesh.faces) for g in scene.groups)
    print(
        f"Saved IngeTrazo project: {igz_path} ({len(scene.groups)} components, {total_faces} faces)"
    )


if __name__ == "__main__":
    main()
