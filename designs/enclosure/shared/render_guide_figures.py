"""Render studio PBR technical figures (fig1-assembled.png, fig2-orthographic.png,
fig3-exploded.png) directly from the live Three.js Product Guide HTML using headless Edge.

Run after updating viewer/cube-scene.json and building the HTML:
    python -B designs/enclosure/shared/render_guide_figures.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from guides.packaging import find_browser

GUIDE_DIR = ROOT / "releases/enclosure/freemocap-camera-cube-enclosure"
HTML_PATH = GUIDE_DIR / "freemocap-camera-cube-enclosure.html"
IMG_DIR = GUIDE_DIR / "images"
WORK_DIR = ROOT / "generated/enclosure/guide_figures"
WORK_DIR.mkdir(parents=True, exist_ok=True)


def capture(browser: Path, query: str, width: int, height: int, out_png: Path) -> None:
    tmp = Path(tempfile.mkdtemp(prefix="fmc_fig_"))
    try:
        url = HTML_PATH.resolve().as_uri() + "?" + query
        cmd = [
            str(browser),
            "--headless",
            "--enable-webgl",
            "--use-gl=angle",
            "--use-angle=swiftshader",
            "--enable-unsafe-swiftshader",
            "--hide-scrollbars",
            "--virtual-time-budget=8000",
            f"--window-size={width},{height}",
            f"--user-data-dir={tmp}",
            f"--screenshot={out_png}",
            url,
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        assert res.returncode == 0 and out_png.exists(), f"Edge capture failed for {query}: {res.stderr}"
        print(f"  [OK] {out_png.name} ({Image.open(out_png).size})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main() -> None:
    browser = find_browser()
    assert browser is not None, "No local Edge/Chrome browser found!"
    print(f"Using browser: {browser}")

    # 1. Fig 1: Panel A (assembled) + Panel B (5-cam overlap) -> 1800 x 640
    p1a = WORK_DIR / "fig1a.png"
    p1b = WORK_DIR / "fig1b.png"
    capture(browser, "exportFig=hero_a", 900, 640, p1a)
    capture(browser, "exportFig=hero_b", 900, 640, p1b)
    im_a = Image.open(p1a).convert("RGB").resize((900, 640), Image.Resampling.LANCZOS)
    im_b = Image.open(p1b).convert("RGB").resize((900, 640), Image.Resampling.LANCZOS)
    fig1 = Image.new("RGB", (1800, 640), (255, 255, 255))
    fig1.paste(im_a, (0, 0))
    fig1.paste(im_b, (900, 0))
    fig1.save(IMG_DIR / "fig1-assembled.png", optimize=True)
    print(f"Wrote {IMG_DIR / 'fig1-assembled.png'} ({fig1.size})")

    # 2. Fig 2: Live Orthographic Multiview (Front / Side / Top) -> 1800 x 560
    p2 = WORK_DIR / "fig2.png"
    capture(browser, "exportFig=multiview", 1800, 560, p2)
    im2 = Image.open(p2).convert("RGB").resize((1800, 560), Image.Resampling.LANCZOS)
    im2.save(IMG_DIR / "fig2-orthographic.png", optimize=True)
    print(f"Wrote {IMG_DIR / 'fig2-orthographic.png'} ({im2.size})")

    # 3. Fig 3: Exploded Assembly + Exact 3D-Projected BOM Callouts -> 1280 x 800
    p3 = WORK_DIR / "fig3.png"
    capture(browser, "exportFig=exploded", 1280, 800, p3)
    im3 = Image.open(p3).convert("RGB").resize((1280, 800), Image.Resampling.LANCZOS)
    im3.save(IMG_DIR / "fig3-exploded.png", optimize=True)
    print(f"Wrote {IMG_DIR / 'fig3-exploded.png'} ({im3.size})")


if __name__ == "__main__":
    main()
