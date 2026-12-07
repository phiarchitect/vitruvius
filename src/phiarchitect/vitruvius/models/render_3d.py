"""Software Z-buffered 3D architectural studio renderer for Vitruvius Temples (Books III & IV).

Renders crisp anti-aliased orthographic and 3/4 architectural views (warm travertine lighting,
directional key/fill/rim illumination, and sharp crease-edge ink lines) directly from the 42
watertight :class:`TempleComponentMesh3D` solids into PNG plates for documentation and EPUB.
"""

from __future__ import annotations

import math
from fractions import Fraction
from pathlib import Path
from typing import Any

from .mesh_primitives import compute_crease_edges
from .temple_3d import (
    TEMPLE_CATALOG,
    TempleComponentMesh3D,
    build_temple_components_3d,
)

__all__ = [
    "render_all_3d_studio_plates",
    "render_eustyle_vs_doric_3d_png",
    "render_six_temples_3d_png",
    "render_temple_triptych_png",
]


def _require_render_deps() -> tuple[Any, Any, Any, Any]:
    """Import optional numpy + Pillow dependencies lazily so core modeling stays stdlib-only."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont

    return np, Image, ImageDraw, ImageFont


def _load_font(size: int, bold: bool = False) -> object:
    from PIL import ImageFont

    candidates = (
        [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
        ]
    )
    for path in candidates:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _render_panel(
    components: list[tuple[TempleComponentMesh3D, float, float, float]],
    *,
    width: int,
    height: int,
    yaw_deg: float = -28.0,
    pitch_deg: float = 13.0,
    zoom_margin: float = 1.12,
    bg_rgb: tuple[int, int, int] = (18, 23, 33),
    crop_box: tuple[float, float, float, float, float, float] | None = None,
    return_proj_centers: bool = False,
) -> tuple[Any, list[tuple[str, float, float, float]]]:
    """Rasterize ``(component, x_off, y_off, z_off)`` tuples with vectorized Z-buffering."""
    np, Image, _, _ = _require_render_deps()

    yaw = math.radians(yaw_deg)
    pitch = math.radians(pitch_deg)
    cam_dir = np.array(
        [
            math.sin(yaw) * math.cos(pitch),
            -math.cos(yaw) * math.cos(pitch),
            math.sin(pitch),
        ],
        dtype=np.float64,
    )
    world_up = np.array([0.0, 0.0, 1.0], dtype=np.float64)
    right = np.cross(world_up, cam_dir)
    right /= np.linalg.norm(right)
    up = np.cross(cam_dir, right)
    up /= np.linalg.norm(up)

    all_v0: list[Any] = []
    all_v1: list[Any] = []
    all_v2: list[Any] = []
    all_col: list[Any] = []
    edge_segs: list[Any] = []
    comp_world_centers: list[tuple[str, Any]] = []

    for comp, x_off, y_off, z_off in components:
        verts_np = np.asarray(comp.vertices, dtype=np.float64)
        verts_np[:, 0] += x_off
        verts_np[:, 1] += y_off
        verts_np[:, 2] += z_off
        faces_np = np.asarray(comp.faces, dtype=np.int32)
        all_v0.append(verts_np[faces_np[:, 0]])
        all_v1.append(verts_np[faces_np[:, 1]])
        all_v2.append(verts_np[faces_np[:, 2]])
        c_arr = np.broadcast_to(
            np.asarray(comp.color_rgb, dtype=np.float64), (len(faces_np), 3)
        ).copy()
        all_col.append(c_arr)
        comp_world_centers.append((comp.name, verts_np.mean(axis=0)))

        raw_edges = compute_crease_edges(verts_np.tolist(), comp.faces, angle_deg=36.0)
        if raw_edges:
            edge_segs.append(np.asarray(raw_edges, dtype=np.float64).reshape(-1, 2, 3))

    v0 = np.concatenate(all_v0, axis=0)
    v1 = np.concatenate(all_v1, axis=0)
    v2 = np.concatenate(all_v2, axis=0)
    col = np.concatenate(all_col, axis=0)

    all_pts = np.concatenate([v0, v1, v2], axis=0)
    if crop_box is not None:
        x0, x1, y0, y1, z0, z1 = crop_box
        in_box = (
            (all_pts[:, 0] >= x0)
            & (all_pts[:, 0] <= x1)
            & (all_pts[:, 1] >= y0)
            & (all_pts[:, 1] <= y1)
            & (all_pts[:, 2] >= z0)
            & (all_pts[:, 2] <= z1)
        )
        fit_pts = all_pts[in_box] if np.any(in_box) else all_pts
    else:
        fit_pts = all_pts

    fit_u = fit_pts @ right
    fit_v = fit_pts @ up
    u_min, u_max = float(fit_u.min()), float(fit_u.max())
    v_min, v_max = float(fit_v.min()), float(fit_v.max())
    u_mid = 0.5 * (u_min + u_max)
    v_mid = 0.5 * (v_min + v_max)
    span_u = max(u_max - u_min, 1e-4)
    span_v = max(v_max - v_min, 1e-4)
    scale = min(width / (span_u * zoom_margin), height / (span_v * zoom_margin))

    def proj(pts: object) -> tuple[Any, Any, Any]:
        px = (pts @ right - u_mid) * scale + 0.5 * width
        py = 0.5 * height - (pts @ up - v_mid) * scale
        pz = pts @ cam_dir
        return px, py, pz

    e1 = v1 - v0
    e2 = v2 - v0
    nrm = np.cross(e1, e2)
    nlen = np.linalg.norm(nrm, axis=1, keepdims=True)
    nrm = np.divide(nrm, np.maximum(nlen, 1e-12))

    facing = nrm @ cam_dir
    keep = facing > 0.0
    v0, v1, v2, col, nrm = v0[keep], v1[keep], v2[keep], col[keep], nrm[keep]

    key_dir = np.array([0.46, -0.70, 0.54], dtype=np.float64)
    key_dir /= np.linalg.norm(key_dir)
    fill_dir = np.array([-0.65, -0.35, 0.30], dtype=np.float64)
    fill_dir /= np.linalg.norm(fill_dir)
    rim_dir = np.array([-0.25, 0.85, 0.45], dtype=np.float64)
    rim_dir /= np.linalg.norm(rim_dir)

    d_key = np.clip(nrm @ key_dir, 0.0, 1.0)
    d_fill = np.clip(nrm @ fill_dir, 0.0, 1.0)
    d_rim = np.clip(nrm @ rim_dir, 0.0, 1.0)
    up_hemi = 0.5 * (nrm[:, 2] + 1.0)

    lit = np.zeros_like(col)
    lit[:, 0] = col[:, 0] * (0.24 + 0.72 * d_key + 0.16 * d_fill + 0.14 * d_rim + 0.08 * up_hemi)
    lit[:, 1] = col[:, 1] * (0.24 + 0.69 * d_key + 0.19 * d_fill + 0.14 * d_rim + 0.09 * up_hemi)
    lit[:, 2] = col[:, 2] * (0.26 + 0.62 * d_key + 0.24 * d_fill + 0.16 * d_rim + 0.11 * up_hemi)
    lit = np.clip(lit * 255.0, 0.0, 255.0).astype(np.uint8)

    x0, y0, z0 = proj(v0)
    x1, y1, z1 = proj(v1)
    x2, y2, z2 = proj(v2)

    img_buf = np.empty((height, width, 3), dtype=np.uint8)
    img_buf[:, :, 0] = bg_rgb[0]
    img_buf[:, :, 1] = bg_rgb[1]
    img_buf[:, :, 2] = bg_rgb[2]
    z_buf = np.full((height, width), -1e18, dtype=np.float64)

    for i in range(len(v0)):
        ax, ay, az = x0[i], y0[i], z0[i]
        bx, by, bz = x1[i], y1[i], z1[i]
        cx, cy, cz = x2[i], y2[i], z2[i]

        min_x = max(0, int(math.floor(min(ax, bx, cx))))
        max_x = min(width - 1, int(math.ceil(max(ax, bx, cx))))
        min_y = max(0, int(math.floor(min(ay, by, cy))))
        max_y = min(height - 1, int(math.ceil(max(ay, by, cy))))
        if min_x > max_x or min_y > max_y:
            continue

        denom = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(denom) < 1e-6:
            continue

        xs = np.arange(min_x, max_x + 1, dtype=np.float64) + 0.5
        ys = np.arange(min_y, max_y + 1, dtype=np.float64) + 0.5
        gx, gy = np.meshgrid(xs, ys)

        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / denom
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / denom
        w2 = 1.0 - w0 - w1

        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not np.any(inside):
            continue

        zp = w0 * az + w1 * bz + w2 * cz
        sub_z = z_buf[min_y : max_y + 1, min_x : max_x + 1]
        mask = inside & (zp > sub_z)
        if np.any(mask):
            sub_z[mask] = zp[mask]
            sub_img = img_buf[min_y : max_y + 1, min_x : max_x + 1]
            sub_img[mask] = lit[i]

    if edge_segs:
        segs = np.concatenate(edge_segs, axis=0)
        p0x, p0y, p0z = proj(segs[:, 0, :])
        p1x, p1y, p1z = proj(segs[:, 1, :])
        edge_bias = 0.045
        for i in range(len(segs)):
            dx = p1x[i] - p0x[i]
            dy = p1y[i] - p0y[i]
            steps = int(max(abs(dx), abs(dy)))
            if steps <= 0 or steps > max(width, height) * 2:
                continue
            ts = np.linspace(0.0, 1.0, steps + 1)
            ex = np.rint(p0x[i] + dx * ts).astype(np.int32)
            ey = np.rint(p0y[i] + dy * ts).astype(np.int32)
            ez = p0z[i] + (p1z[i] - p0z[i]) * ts + edge_bias
            ok = (ex >= 0) & (ex < width) & (ey >= 0) & (ey < height)
            ex, ey, ez = ex[ok], ey[ok], ez[ok]
            vis = ez >= z_buf[ey, ex]
            if np.any(vis):
                vx, vy = ex[vis], ey[vis]
                blended = img_buf[vy, vx].astype(np.float64) * 0.62 + 12.0
                img_buf[vy, vx] = blended.astype(np.uint8)

    pil_img = Image.fromarray(img_buf, mode="RGB")

    proj_centers: list[tuple[str, float, float, float]] = []
    if return_proj_centers:
        for cname, wpt in comp_world_centers:
            px, py, _ = proj(wpt.reshape(1, 3))
            proj_centers.append((cname, float(px[0]), float(py[0]), float(wpt[2])))

    return pil_img, proj_centers


def render_six_temples_3d_png(
    out_path: Path, column_diameter_mm: Fraction = Fraction(900)
) -> Path:
    """Render a 3×2 architectural showcase plate of all 6 canonical Vitruvian temples in 3D."""
    _, Image, ImageDraw, _ = _require_render_deps()
    slugs = ("pycnostyle", "systyle", "eustyle", "diastyle", "araeostyle", "doric_42m")
    pw, ph = 520, 400
    gap = 20
    margin = 24
    w = margin * 2 + pw * 3 + gap * 2
    h = 92 + ph * 2 + gap + 24

    canvas = Image.new("RGB", (w, h), (14, 18, 26))
    draw = ImageDraw.Draw(canvas)
    f_title = _load_font(22, bold=True)
    f_sub = _load_font(13, bold=False)
    f_hdr = _load_font(15, bold=True)
    f_meta = _load_font(12, bold=False)

    draw.text(
        (margin, 16),
        "Vitruvius (Books III & IV) — All 6 Canonical Temples Modeled in Component 3D",
        fill=(242, 236, 224),
        font=f_title,
    )
    draw.text(
        (margin, 46),
        "42 individually watertight 3D components (7 per temple) at D = 900 mm · "
        "5 Book III intercolumniation species + Book IV Ch. 3 Hexastyle Doric (42 M)",
        fill=(155, 168, 188),
        font=f_sub,
    )

    for idx, slug in enumerate(slugs):
        spec = TEMPLE_CATALOG[slug]
        comps = build_temple_components_3d(
            slug, columns=spec.columns, column_diameter_mm=column_diameter_mm
        )
        col = idx % 3
        row = idx // 3
        x0 = margin + col * (pw + gap)
        y0 = 84 + row * (ph + gap)

        panel, _ = _render_panel(
            [(c, 0.0, 0.0, 0.0) for c in comps],
            width=pw - 2,
            height=ph - 62,
            yaw_deg=-26.0,
            pitch_deg=14.0,
            zoom_margin=1.10,
            bg_rgb=(18, 23, 33),
        )
        draw.rectangle(
            [x0, y0, x0 + pw - 1, y0 + ph - 1], fill=(18, 23, 33), outline=(42, 52, 68)
        )
        canvas.paste(panel, (x0 + 1, y0 + 54))
        draw.text((x0 + 14, y0 + 10), spec.title, fill=(235, 188, 92), font=f_hdr)
        draw.text(
            (x0 + 14, y0 + 31),
            f"{spec.book_ref} · Front {spec.front_width_label} · Clear {spec.clear_bay_label}",
            fill=(166, 179, 198),
            font=f_meta,
        )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG", optimize=True)
    return out_path


def render_eustyle_vs_doric_3d_png(
    out_path: Path, column_diameter_mm: Fraction = Fraction(900)
) -> Path:
    """Render side-by-side 3D architectural close-ups of Eustyle Ionic (18 D) vs. Doric (42 M)."""
    _, Image, ImageDraw, _ = _require_render_deps()
    d = float(column_diameter_mm) / 1000.0
    pw, ph = 720, 560
    w = pw * 2 + 64
    h = ph + 135

    canvas = Image.new("RGB", (w, h), (14, 18, 26))
    draw = ImageDraw.Draw(canvas)
    f_title = _load_font(22, bold=True)
    f_sub = _load_font(13, bold=False)
    f_hdr = _load_font(15, bold=True)
    f_meta = _load_font(12, bold=False)

    draw.text(
        (24, 16),
        "Vitruvius — Book III Eustyle Ionic (18 D) vs. Book IV Diastyle Doric (42 M)",
        fill=(242, 236, 224),
        font=f_title,
    )
    draw.text(
        (24, 46),
        "Direct 3D close-up comparison of capitals, architrave fasciae/guttae, triglyph-metope "
        "frieze, dentils/mutules, and 1/9-span recessed pediments",
        fill=(155, 168, 188),
        font=f_sub,
    )

    pairs = [
        (
            "eustyle",
            "Book III Eustyle Ionic (18 D Front · 9½ D Columns)",
            "24-flute shafts · Attic bases · Twin spiral volutes · 3-fascia architrave · Dentils",
        ),
        (
            "doric_42m",
            "Book IV Hexastyle Doric (42 M Front · 14 M Columns)",
            "20-flute baseless shafts · Regulae & 6 guttae · 17 Triglyphs · 16 Metopes · Mutules",
        ),
    ]

    for idx, (slug, hdr, desc) in enumerate(pairs):
        spec = TEMPLE_CATALOG[slug]
        comps = build_temple_components_3d(
            slug, columns=spec.columns, column_diameter_mm=column_diameter_mm
        )
        # Crop tightly on front-left corner + central bays from upper shafts through pediment
        xs = [v[0] for c in comps for v in c.vertices]
        ys = [v[1] for c in comps for v in c.vertices]
        zs = [v[2] for c in comps for v in c.vertices]
        x_min, x_max = min(xs), max(xs)
        y_min = min(ys)
        z_max = max(zs)
        crop = (
            x_min - 0.2 * d,
            x_min + 0.56 * (x_max - x_min),
            y_min - 0.2 * d,
            y_min + 3.2 * d,
            z_max - 6.6 * d,
            z_max + 0.2 * d,
        )
        panel, _ = _render_panel(
            [(c, 0.0, 0.0, 0.0) for c in comps],
            width=pw - 2,
            height=ph - 36,
            yaw_deg=-22.0,
            pitch_deg=10.0,
            zoom_margin=1.08,
            bg_rgb=(18, 23, 33),
            crop_box=crop,
        )
        x0 = 24 + idx * (pw + 16)
        y0 = 78
        draw.rectangle(
            [x0, y0, x0 + pw - 1, y0 + ph - 1], fill=(18, 23, 33), outline=(42, 52, 68)
        )
        canvas.paste(panel, (x0 + 1, y0 + 35))
        draw.text((x0 + 14, y0 + 10), hdr, fill=(235, 188, 92), font=f_hdr)
        draw.text((x0 + pw // 2, h - 22), desc, fill=(176, 188, 206), font=f_meta, anchor="mm")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG", optimize=True)
    return out_path


def render_temple_triptych_png(
    temple_slug: str,
    out_path: Path,
    column_diameter_mm: Fraction = Fraction(900),
) -> Path:
    """Render a 4-panel 3D study plate: Assembled, Elevation, Exploded 7-Part, and Detail."""
    _, Image, ImageDraw, _ = _require_render_deps()
    spec = TEMPLE_CATALOG[temple_slug]
    comps = build_temple_components_3d(
        temple_slug, columns=spec.columns, column_diameter_mm=column_diameter_mm
    )
    d = float(column_diameter_mm) / 1000.0

    w, h = 1560, 960
    canvas = Image.new("RGB", (w, h), (14, 18, 26))
    draw = ImageDraw.Draw(canvas)
    f_title = _load_font(22, bold=True)
    f_sub = _load_font(13, bold=False)
    f_hdr = _load_font(14, bold=True)
    f_lbl = _load_font(11, bold=True)
    f_meta = _load_font(11, bold=False)

    draw.text(
        (24, 16),
        f"Vitruvius — {spec.title} ({spec.book_ref})",
        fill=(242, 236, 224),
        font=f_title,
    )
    draw.text(
        (24, 46),
        f"{spec.latin_subtitle} · Front {spec.front_width_label} · "
        f"Columns {spec.column_height_label} · 7 Individually Watertight 3D Components",
        fill=(155, 168, 188),
        font=f_sub,
    )

    # Panel 1 (Top-Left): Assembled 3/4 View
    p1_w, p1_h = 748, 418
    p1, _ = _render_panel(
        [(c, 0.0, 0.0, 0.0) for c in comps],
        width=p1_w - 2,
        height=p1_h - 34,
        yaw_deg=-28.0,
        pitch_deg=14.0,
        zoom_margin=1.10,
        bg_rgb=(18, 23, 33),
    )
    draw.rectangle([24, 80, 24 + p1_w - 1, 80 + p1_h - 1], fill=(18, 23, 33), outline=(42, 52, 68))
    canvas.paste(p1, (25, 113))
    draw.text(
        (38, 90),
        "1. Assembled Temple Portico (3/4 Architectural View)",
        fill=(235, 188, 92),
        font=f_hdr,
    )

    # Panel 2 (Bottom-Left): True Front Orthographic Elevation
    y_bot = 80 + p1_h + 18
    p2_h = 420
    p2, _ = _render_panel(
        [(c, 0.0, 0.0, 0.0) for c in comps],
        width=p1_w - 2,
        height=p2_h - 34,
        yaw_deg=0.0,
        pitch_deg=0.5,
        zoom_margin=1.10,
        bg_rgb=(18, 23, 33),
    )
    draw.rectangle(
        [24, y_bot, 24 + p1_w - 1, y_bot + p2_h - 1], fill=(18, 23, 33), outline=(42, 52, 68)
    )
    canvas.paste(p2, (25, y_bot + 33))
    draw.text(
        (38, y_bot + 10),
        f"2. Orthographic Front Elevation ({spec.front_width_label} · "
        f"Clear {spec.clear_bay_label})",
        fill=(235, 188, 92),
        font=f_hdr,
    )

    # Panel 3 (Top-Right): Exploded 7-Component Breakdown with Callouts
    x_rt = 24 + p1_w + 16
    p3_w = w - x_rt - 24
    explode_steps = {
        "crepidoma": 0,
        "cella_pronaos": 1,
        "colonnade_shafts": 2,
        "colonnade_capitals": 3,
        "architrave": 4,
        "frieze": 5,
        "cornice_pediment": 6,
    }
    gap_z = 1.25 * d
    exploded = [(c, 0.0, 0.0, explode_steps[c.name] * gap_z) for c in comps]
    p3, centers = _render_panel(
        exploded,
        width=p3_w - 220,
        height=p1_h - 34,
        yaw_deg=-26.0,
        pitch_deg=14.0,
        zoom_margin=1.12,
        bg_rgb=(18, 23, 33),
        return_proj_centers=True,
    )
    draw.rectangle(
        [x_rt, 80, x_rt + p3_w - 1, 80 + p1_h - 1], fill=(18, 23, 33), outline=(42, 52, 68)
    )
    canvas.paste(p3, (x_rt + 2, 113))
    draw.text(
        (x_rt + 14, 90), "3. Exploded 7-Component Assembly", fill=(235, 188, 92), font=f_hdr
    )

    comp_by_name = {c.name: c for c in comps}
    sorted_centers = sorted(centers, key=lambda item: item[2])
    label_x = x_rt + p3_w - 210
    prev_ly = 126.0
    for cname, px, py, _ in sorted_centers:
        comp = comp_by_name[cname]
        ly = max(prev_ly, 113.0 + py)
        ly = min(ly, 80.0 + p1_h - 24.0)
        prev_ly = ly + 44.0
        sx = x_rt + 2 + px
        sy = 113 + py
        draw.line([(sx + 48, sy), (label_x - 8, ly)], fill=(201, 146, 26), width=1)
        draw.ellipse([sx + 45, sy - 3, sx + 51, sy + 3], fill=(235, 188, 92))
        draw.text((label_x, ly - 9), comp.title, fill=(242, 236, 224), font=f_lbl)
        draw.text(
            (label_x, ly + 5),
            f"{comp.ifc_class} · {len(comp.faces):,} tris",
            fill=(155, 168, 188),
            font=f_meta,
        )

    # Panel 4 (Bottom-Right): Entablature, Capital & Pediment Detail Close-Up
    xs = [v[0] for c in comps for v in c.vertices]
    ys = [v[1] for c in comps for v in c.vertices]
    zs = [v[2] for c in comps for v in c.vertices]
    x_min, x_max = min(xs), max(xs)
    y_min = min(ys)
    z_max = max(zs)
    crop = (
        x_min - 0.2 * d,
        x_min + 0.56 * (x_max - x_min),
        y_min - 0.2 * d,
        y_min + 3.2 * d,
        z_max - 6.5 * d,
        z_max + 0.2 * d,
    )
    p4, _ = _render_panel(
        [(c, 0.0, 0.0, 0.0) for c in comps],
        width=p3_w - 2,
        height=p2_h - 34,
        yaw_deg=-24.0,
        pitch_deg=12.0,
        zoom_margin=1.08,
        bg_rgb=(18, 23, 33),
        crop_box=crop,
    )
    draw.rectangle(
        [x_rt, y_bot, x_rt + p3_w - 1, y_bot + p2_h - 1], fill=(18, 23, 33), outline=(42, 52, 68)
    )
    canvas.paste(p4, (x_rt + 1, y_bot + 33))
    draw.text(
        (x_rt + 14, y_bot + 10),
        "4. Capital, Entablature & Recessed Pediment Detail",
        fill=(235, 188, 92),
        font=f_hdr,
    )

    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, format="PNG", optimize=True)
    return out_path


def render_all_3d_studio_plates(
    img_dir: Path, column_diameter_mm: Fraction = Fraction(900)
) -> list[Path]:
    """Render all 8 studio 3D PNG plates (6-temple gallery, Ionic vs. Doric, and 6 sheets)."""
    outputs: list[Path] = []
    outputs.append(
        render_six_temples_3d_png(
            img_dir / "vitruvius_six_temples_3d.png", column_diameter_mm=column_diameter_mm
        )
    )
    outputs.append(
        render_eustyle_vs_doric_3d_png(
            img_dir / "vitruvius_eustyle_vs_doric_3d.png", column_diameter_mm=column_diameter_mm
        )
    )
    for slug in TEMPLE_CATALOG:
        outputs.append(
            render_temple_triptych_png(
                slug, img_dir / f"vitruvius_3d_{slug}.png", column_diameter_mm=column_diameter_mm
            )
        )
    return outputs
