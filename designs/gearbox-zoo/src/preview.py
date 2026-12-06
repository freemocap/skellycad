"""Render color-coded overview and per-mechanism close-up panels for Gearbox Zoo.

Uses SkellyCAD's tooling Python (tools/cad/.venv/Scripts/python.exe) with
trimesh + numpy + PIL so rendering runs fast and deterministically.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import trimesh as tm
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "generated" / "gearbox-zoo" / "r001"
MANIFEST = json.loads((OUT_DIR / "manifest.json").read_text(encoding="utf-8"))

BG_COLOR = (246, 247, 249)
TEXT_DARK = (26, 35, 48)
TEXT_MUTED = (82, 96, 114)


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
    ]:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def load_font_bold(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for candidate in [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
    ]:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return load_font(size)


def make_axes(view_dir: tuple[float, float, float]) -> np.ndarray:
    view = np.array(view_dir, dtype=float)
    view /= np.linalg.norm(view)
    up_hint = np.array([0.0, 1.0, 0.0]) if abs(view[2]) > 0.95 else np.array([0.0, 0.0, 1.0])
    right = np.cross(up_hint, view)
    right /= np.linalg.norm(right)
    up = np.cross(view, right)
    return np.array([right, up, view])


def render_meshes(
    meshes_and_colors: list[tuple[tm.Trimesh, tuple[float, float, float]]],
    view_dir: tuple[float, float, float],
    size: tuple[int, int],
    margin: int = 24,
) -> Image.Image:
    """Fast z-buffered Gouraud-like flat-shaded orthographic rasterizer."""
    axes = make_axes(view_dir)
    all_pts = np.vstack([m.vertices @ axes.T for m, _ in meshes_and_colors])
    lo = all_pts[:, :2].min(axis=0)
    hi = all_pts[:, :2].max(axis=0)
    span = np.maximum(hi - lo, 1e-6)
    scale = min((size[0] - 2 * margin) / span[0], (size[1] - 2 * margin) / span[1])
    cx = 0.5 * (lo[0] + hi[0])
    cy = 0.5 * (lo[1] + hi[1])

    w_img, h_img = size
    pixels = np.full((h_img, w_img, 3), BG_COLOR, dtype=np.uint8)
    depth = np.full((h_img, w_img), -np.inf, dtype=np.float32)

    light1 = np.array([-0.35, 0.45, 0.82])
    light1 /= np.linalg.norm(light1)
    light2 = np.array([0.55, -0.35, 0.75])
    light2 /= np.linalg.norm(light2)

    for mesh, rgb in meshes_and_colors:
        p = mesh.vertices @ axes.T
        sx = (p[:, 0] - cx) * scale + w_img * 0.5
        sy = h_img * 0.5 - (p[:, 1] - cy) * scale
        xy = np.column_stack([sx, sy])
        f_normals = mesh.face_normals @ axes.T
        base = np.array(rgb, dtype=float) * 255.0

        # Backface cull in orthographic view (keep z-normal > -0.05)
        faces = mesh.faces
        vis = f_normals[:, 2] > -0.05
        faces = faces[vis]
        fn = f_normals[vis]

        for f, n in zip(faces, fn):
            tri = xy[f]
            xmin = max(int(math.floor(tri[:, 0].min())), 0)
            xmax = min(int(math.ceil(tri[:, 0].max())), w_img - 1)
            ymin = max(int(math.floor(tri[:, 1].min())), 0)
            ymax = min(int(math.ceil(tri[:, 1].max())), h_img - 1)
            if xmin > xmax or ymin > ymax:
                continue
            a, b, c = tri
            den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
            if abs(den) < 1e-8:
                continue
            xs = np.arange(xmin, xmax + 1, dtype=np.float32) + 0.5
            ys = np.arange(ymin, ymax + 1, dtype=np.float32) + 0.5
            xx, yy = np.meshgrid(xs, ys)
            u = ((b[1] - c[1]) * (xx - c[0]) + (c[0] - b[0]) * (yy - c[1])) / den
            v = ((c[1] - a[1]) * (xx - c[0]) + (a[0] - c[0]) * (yy - c[1])) / den
            ww = 1.0 - u - v
            z = u * p[f[0], 2] + v * p[f[1], 2] + ww * p[f[2], 2]
            sub_depth = depth[ymin:ymax + 1, xmin:xmax + 1]
            mask = (u >= -1e-4) & (v >= -1e-4) & (ww >= -1e-4) & (z > sub_depth)
            if not np.any(mask):
                continue
            diffuse = 0.42 + 0.48 * max(float(n @ light1), 0.0) + 0.16 * max(float(n @ light2), 0.0)
            shade = np.clip(base * diffuse, 0, 255).astype(np.uint8)
            sub_depth[mask] = z[mask]
            pixels[ymin:ymax + 1, xmin:xmax + 1][mask] = shade

    return Image.fromarray(pixels)


import math  # noqa: E402


def main() -> None:
    loaded: list[tuple[dict, tm.Trimesh]] = []
    for p in MANIFEST["parts"]:
        stl_path = OUT_DIR / p["stl"]
        mesh = tm.load_mesh(stl_path, force="mesh")
        loaded.append((p, mesh))

    # --- 1. Hero Overview (Isometric + Top-Down side-by-side) ---
    all_pairs = [(m, tuple(p["color"])) for p, m in loaded]
    iso_img = render_meshes(all_pairs, (0.55, -0.70, 0.72), (820, 740), margin=26)
    top_img = render_meshes(all_pairs, (0.0, 0.0, 1.0), (740, 740), margin=26)

    canvas = Image.new("RGB", (1600, 860), BG_COLOR)
    canvas.paste(iso_img, (20, 70))
    canvas.paste(top_img, (845, 70))

    d = ImageDraw.Draw(canvas)
    f_title = load_font_bold(28)
    f_sub = load_font(18)
    f_leg = load_font_bold(17)

    d.text((28, 18), "Gearbox Zoo — 4-in-1 Print-in-Place Sampler (162 x 162 mm, PETG/PLA)", font=f_title, fill=TEXT_DARK)
    d.text((28, 52), "Left: Isometric view (thumb inputs on top)   |   Right: Top-down plan view (all 4 mechanisms)", font=f_sub, fill=TEXT_MUTED)

    # Color legend along bottom
    legend = [
        ((74, 84, 105), "Fixed Frame / Stator / Pins"),
        ((230, 153, 36), "Input Shaft / Thumb Knob"),
        ((41, 158, 143), "Rolling / Flexing Element"),
        ((232, 112, 82), "Reduced Output"),
    ]
    lx = 28
    ly = 820
    for rgb, label in legend:
        d.rounded_rectangle([lx, ly, lx + 20, ly + 20], radius=4, fill=rgb)
        d.text((lx + 28, ly - 1), label, font=f_leg, fill=TEXT_DARK)
        lx += 365

    overview_path = OUT_DIR / "gearbox-zoo-overview.png"
    canvas.save(overview_path)
    print("Saved:", overview_path)

    # --- 2. 2x2 Close-Up Detail Sheet (each mechanism enlarged in ISO) ---
    bays = [
        ("Bay1_Herringbone_Planetary_4to1", "1. Herringbone Planetary (4:1)", "Zs=9, Zp=9, Zr=27 (m=2.0) | Double-helical self-centering"),
        ("Bay2_Wolfrom_SplitRing_36to1", "2. Wolfrom Split-Ring (36:1)", "Bottom Z9/Z27 + Top Z8/Z27 | Outer sleeve creeps at 1/36x"),
        ("Bay3_Cycloidal_Drive_10to1", "3. Cycloidal Drive (-10:1)", "11 fixed pins, 10-lobe disk, e=1.5 mm | 4-pin wobble output"),
        ("Bay4_StrainWave_Harmonic_20to1", "4. Strain-Wave Harmonic (-20:1)", "Zc=42 circular, Zf=40 flexspline | Elliptical wave engagement"),
    ]
    detail = Image.new("RGB", (1500, 1260), BG_COLOR)
    dd = ImageDraw.Draw(detail)
    dd.text((28, 18), "Gearbox Zoo — Close-Up Mechanism Breakdown", font=f_title, fill=TEXT_DARK)

    for idx, (grp_name, title, subtitle) in enumerate(bays):
        col = idx % 2
        row = idx // 2
        x0 = 25 + col * 735
        y0 = 70 + row * 585
        bay_pairs = [(m, tuple(p["color"])) for p, m in loaded if p["group"] == grp_name]
        # Render slightly steeper iso so teeth, lobes, and elliptical gaps are crystal clear
        panel = render_meshes(bay_pairs, (0.38, -0.58, 0.85), (710, 505), margin=22)
        detail.paste(panel, (x0, y0 + 58))
        dd.text((x0 + 8, y0), title, font=load_font_bold(22), fill=TEXT_DARK)
        dd.text((x0 + 8, y0 + 28), subtitle, font=load_font(16), fill=TEXT_MUTED)

    details_path = OUT_DIR / "gearbox-zoo-details.png"
    detail.save(details_path)
    print("Saved:", details_path)


if __name__ == "__main__":
    main()
