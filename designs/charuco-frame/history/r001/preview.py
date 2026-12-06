"""Render crisp annotated multi-view geometry previews for ChArUco frame R001.

Uses the exact STL meshes exported from the native FreeCAD B-Rep build so every
pixel reflects actual built geometry.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import trimesh as tm
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated" / "charuco-frame" / "r001"
MESH_DIR = GEN / "meshes"


def get_font(size: int):
    for candidate in (
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
    ):
        p = Path(candidate)
        if p.is_file():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def get_bold_font(size: int):
    for candidate in (
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ):
        p = Path(candidate)
        if p.is_file():
            return ImageFont.truetype(str(p), size)
    return get_font(size)


def make_axes(view_dir: tuple[float, float, float], up_hint=(0.0, 0.0, 1.0)) -> np.ndarray:
    v = np.array(view_dir, dtype=float)
    v /= np.linalg.norm(v)
    u = np.array(up_hint, dtype=float)
    r = np.cross(u, v)
    if np.linalg.norm(r) < 1e-6:
        u = np.array([0.0, 1.0, 0.0])
        r = np.cross(u, v)
    r /= np.linalg.norm(r)
    up = np.cross(v, r)
    up /= np.linalg.norm(up)
    return np.array([r, up, v])


def render_panel(
    items: list[tuple[tm.Trimesh, str, float]],
    axes: np.ndarray,
    size: tuple[int, int],
    pad: int = 28,
    bg=(247, 248, 246),
) -> Image.Image:
    """Fast orthographic z-buffered mesh renderer with crisp flat/faceted shading."""
    w, h = size
    all_pts = np.vstack([m.vertices @ axes.T for m, _, _ in items if len(m.vertices)])
    lo = all_pts[:, :2].min(axis=0)
    hi = all_pts[:, :2].max(axis=0)
    span = np.maximum(hi - lo, 1e-3)
    scale = min((w - 2 * pad) / span[0], (h - 2 * pad) / span[1])
    cx = (lo[0] + hi[0]) * 0.5
    cy = (lo[1] + hi[1]) * 0.5

    pixels = np.full((h, w, 3), bg, dtype=np.uint8)
    depth = np.full((h, w), -np.inf, dtype=np.float64)
    light_dir = np.array([-0.32, 0.52, 0.79])
    light_dir /= np.linalg.norm(light_dir)

    # Sort opaque items first, translucent items last
    ordered = sorted(items, key=lambda it: it[2])

    for mesh, hex_color, alpha in ordered:
        pts = mesh.vertices @ axes.T
        xy = np.empty((len(pts), 2), dtype=np.float64)
        xy[:, 0] = w * 0.5 + (pts[:, 0] - cx) * scale
        xy[:, 1] = h * 0.5 - (pts[:, 1] - cy) * scale

        fnorm = mesh.face_normals @ axes.T
        base = np.array([int(hex_color[i : i + 2], 16) for i in (1, 3, 5)], dtype=np.float64)

        faces = mesh.faces
        for fi in range(len(faces)):
            # Back-face culling for opaque solids (skip on translucent)
            nz = fnorm[fi, 2]
            if alpha == 0.0 and nz < -0.05:
                continue
            f = faces[fi]
            tri = xy[f]
            xmin = max(int(np.floor(tri[:, 0].min())), 0)
            xmax = min(int(np.ceil(tri[:, 0].max())), w - 1)
            ymin = max(int(np.floor(tri[:, 1].min())), 0)
            ymax = min(int(np.ceil(tri[:, 1].max())), h - 1)
            if xmin > xmax or ymin > ymax:
                continue
            a, b, c = tri[0], tri[1], tri[2]
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-8:
                continue
            xs = np.arange(xmin, xmax + 1) + 0.5
            ys = np.arange(ymin, ymax + 1) + 0.5
            xx, yy = np.meshgrid(xs, ys)
            u = ((b[1] - c[1]) * (xx - c[0]) + (c[0] - b[0]) * (yy - c[1])) / den
            v = ((c[1] - a[1]) * (xx - c[0]) + (a[0] - c[0]) * (yy - c[1])) / den
            ww = 1.0 - u - v
            inside = (u >= -1e-4) & (v >= -1e-4) & (ww >= -1e-4)
            if not np.any(inside):
                continue
            z = u * pts[f[0], 2] + v * pts[f[1], 2] + ww * pts[f[2], 2]
            sub_d = depth[ymin : ymax + 1, xmin : xmax + 1]
            mask = inside & (z > sub_d)
            if not np.any(mask):
                continue
            n_dot = abs(float(np.dot(fnorm[fi], light_dir)))
            shade_f = np.clip(0.46 + 0.54 * n_dot, 0.25, 1.05)
            col = np.clip(base * shade_f, 0, 255).astype(np.uint8)
            sub_p = pixels[ymin : ymax + 1, xmin : xmax + 1]
            if alpha > 0.0:
                blended = (col * (1.0 - alpha) + sub_p[mask] * alpha).astype(np.uint8)
                sub_p[mask] = blended
            else:
                sub_d[mask] = z[mask]
                sub_p[mask] = col

    return Image.fromarray(pixels)


def load_stl(name: str) -> tm.Trimesh:
    return tm.load_mesh(MESH_DIR / f"{name}.stl", force="mesh")


def _transform_copy(mesh: tm.Trimesh, matrix: np.ndarray) -> tm.Trimesh:
    m = mesh.copy()
    m.apply_transform(matrix)
    return m


def main() -> int:
    COL_PETG = "#2D3640"
    COL_TPU = "#1FA2B0"
    COL_CLIP = "#E6842A"
    COL_BOARD = "#EFEFE9"
    COL_PATTERN = "#1B1D20"

    # -----------------------------------------------------------------------
    # Build full frame items in memory by placing the master meshes cleanly
    # -----------------------------------------------------------------------
    board_m = load_stl("ChArUco_Board_4mm_Ref")
    pat_m = load_stl("ChArUco_5x3_Pattern_Ref")
    long_p = load_stl("long_petg")
    long_t = load_stl("long_tpu")
    short_p = load_stl("short_petg")
    short_t = load_stl("short_tpu")
    corner_p = load_stl("corner_petg")
    corner_t = load_stl("corner_tpu")
    clip_m = load_stl("snap_clip")

    BOARD_W, BOARD_H = 609.6, 457.2
    BOARD_SEAT_Z = 5.8
    LONG_RAIL_LEN = 250.0
    SHORT_RAIL_LEN = 173.8
    SEAM_GAP = 0.2

    def rx(deg):
        return tm.transformations.rotation_matrix(np.radians(deg), [1, 0, 0])

    def ry(deg):
        return tm.transformations.rotation_matrix(np.radians(deg), [0, 1, 0])

    def rz(deg):
        return tm.transformations.rotation_matrix(np.radians(deg), [0, 0, 1])

    def rdiag():
        return tm.transformations.rotation_matrix(np.radians(180), [1, 1, 0])

    def tr(x, y, z):
        return tm.transformations.translation_matrix([x, y, z])

    def place_edge(mesh, edge, offset):
        m_base = tr(0, -BOARD_SEAT_Z, 0) @ rx(-90)
        hw, hh = BOARD_W / 2.0, BOARD_H / 2.0
        if edge == "bottom":
            M = tr(offset, -hh, 0) @ m_base
        elif edge == "top":
            M = tr(offset, hh, 0) @ rx(180) @ m_base
        elif edge == "left":
            M = tr(-hw, offset, 0) @ rdiag() @ m_base
        else:
            M = tr(hw, offset, 0) @ ry(180) @ rdiag() @ m_base
        return _transform_copy(mesh, M)

    full_items = [(board_m, COL_BOARD, 0.0), (pat_m, COL_PATTERN, 0.0)]
    for (cx, cy), deg in [
        ((-BOARD_W / 2, -BOARD_H / 2), 0),
        ((BOARD_W / 2, -BOARD_H / 2), 90),
        ((BOARD_W / 2, BOARD_H / 2), 180),
        ((-BOARD_W / 2, BOARD_H / 2), 270),
    ]:
        M = tr(cx, cy, 0) @ rz(deg)
        full_items.append((_transform_copy(corner_p, M), COL_PETG, 0.0))
        full_items.append((_transform_copy(corner_t, M), COL_TPU, 0.0))

    for edge in ("bottom", "top"):
        for x0 in (-LONG_RAIL_LEN + SEAM_GAP / 2, SEAM_GAP / 2):
            full_items.append((place_edge(long_p, edge, x0), COL_PETG, 0.0))
            full_items.append((place_edge(long_t, edge, x0), COL_TPU, 0.0))
        for sx in (-LONG_RAIL_LEN, 0.0, LONG_RAIL_LEN):
            full_items.append((place_edge(clip_m, edge, sx), COL_CLIP, 0.0))

    for edge in ("left", "right"):
        for y0 in (-SHORT_RAIL_LEN + SEAM_GAP / 2, SEAM_GAP / 2):
            full_items.append((place_edge(short_p, edge, y0), COL_PETG, 0.0))
            full_items.append((place_edge(short_t, edge, y0), COL_TPU, 0.0))
        for sy in (-SHORT_RAIL_LEN, 0.0, SHORT_RAIL_LEN):
            full_items.append((place_edge(clip_m, edge, sy), COL_CLIP, 0.0))

    # Demo exploded corner items directly from exported demo meshes
    demo_items = [
        (load_stl("Demo_Board_Coupon_4mm"), COL_BOARD, 0.0),
        (load_stl("Demo_Corner_PETG"), COL_PETG, 0.0),
        (load_stl("Demo_Corner_TPU"), COL_TPU, 0.0),
        (load_stl("Demo_Test_Rail_X_PETG"), COL_PETG, 0.0),
        (load_stl("Demo_Test_Rail_X_TPU"), COL_TPU, 0.0),
        (load_stl("Demo_Test_Rail_Y_PETG"), COL_PETG, 0.0),
        (load_stl("Demo_Test_Rail_Y_TPU"), COL_TPU, 0.0),
        (load_stl("Demo_Snap_Clip_Exploded"), COL_CLIP, 0.0),
        (load_stl("Demo_Snap_Clip_Seated"), COL_CLIP, 0.0),
    ]

    # Cross-section swatch items (print orientation: spine on Z=0, opening +Z)
    swatch_items = [
        (load_stl("swatch_petg"), COL_PETG, 0.0),
        (load_stl("swatch_tpu"), COL_TPU, 0.0),
        (load_stl("swatch_clip"), COL_CLIP, 0.0),
        (load_stl("swatch_board"), COL_BOARD, 0.35),
    ]

    # Clip close-up
    clip_items = [(clip_m, COL_CLIP, 0.0)]

    # -----------------------------------------------------------------------
    # Compose 2x2 engineering sheet (1600 x 1160)
    # -----------------------------------------------------------------------
    canvas = Image.new("RGB", (1600, 1180), "#F7F8F6")
    draw = ImageDraw.Draw(canvas)
    f_title = get_bold_font(28)
    f_sub = get_bold_font(21)
    f_body = get_font(17)
    f_small = get_font(15)

    draw.text((28, 16), "FreeMoCap ChArUco Edge Frame — R001 Concept Demo (Snapmaker U1)", font=f_title, fill="#1B2632")
    draw.text(
        (28, 52),
        "Nominal 24\" x 18\" (609.6 x 457.2 mm), 4 mm Coroplast | Charcoal: PETG shell  |  Teal: co-printed 95A TPU grip  |  Orange: snap-bowtie clip",
        font=f_body,
        fill="#445566",
    )

    p1 = render_panel(full_items, make_axes((0.32, -0.52, 0.79)), (760, 480))
    p2 = render_panel(demo_items, make_axes((0.35, -0.68, 0.64)), (760, 480))
    p3 = render_panel(swatch_items, make_axes((-0.94, -0.25, 0.23)), (760, 460))
    p4 = render_panel(clip_items, make_axes((0.42, -0.58, 0.70)), (760, 460))

    panels = [
        (p1, 24, 96, "1. Full 24\" x 18\" Perimeter Assembly (12 frame pieces + 12 clips)", "8.2 mm beveled bezel keeps ChArUco squares & quiet zone clear; 1 seam per side"),
        (p2, 816, 96, "2. Exploded Corner & Flush Spine Snap-Joint Demo", "90° mitered corner + 60 mm test rails + exploded & seated snap-bowtie clips"),
        (p3, 24, 646, "3. Cross-Section Swatch (Spine-Down Print Orientation)", "Captive 45° dovetail TPU U-liner w/ twin grip beads (3.4 mm gap) + seated spine clip"),
        (p4, 816, 646, "4. Split-Flexure Snap-Bowtie Joiner Clip (35.4 mm)", "Prints flat support-free; 0.35 mm/side snap catch (~0.33% bending strain in PETG)"),
    ]

    for img, x, y, heading, caption in panels:
        draw.rectangle([x - 2, y - 2, x + img.width + 2, y + img.height + 2], outline="#D4DCE3", width=2)
        canvas.paste(img, (x, y + 32))
        draw.rectangle([x, y, x + img.width, y + 32], fill="#EAEFF3")
        draw.text((x + 12, y + 5), heading, font=f_sub, fill="#1E2D3B")
        draw.text((x + 8, y + img.height + 38), caption, font=f_small, fill="#495A6B")

    out_png = GEN / "charuco-frame-preview.png"
    canvas.save(out_png)
    print(f"SAVED_PREVIEW {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
