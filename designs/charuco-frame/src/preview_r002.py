"""Render crisp annotated previews for R002 test kit and verify exported STLs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import trimesh as tm
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated" / "charuco-frame" / "r002"
REL = ROOT / "releases" / "charuco-frame" / "r002-test-kit"
MESH_DIR = GEN / "meshes"

sys.path.insert(0, str(Path(__file__).resolve().parent))
from preview import get_bold_font, get_font, make_axes, render_panel


def load_gen(name: str) -> tm.Trimesh:
    return tm.load_mesh(MESH_DIR / f"{name}.stl", force="mesh")


def verify_release_stls() -> dict:
    results = {}
    for stl in sorted(REL.glob("*.stl")):
        m = tm.load_mesh(stl, force="mesh")
        bb = m.bounds
        dims = (bb[1] - bb[0]).tolist()
        info = {
            "triangles": int(len(m.faces)),
            "watertight": bool(m.is_watertight),
            "winding_consistent": bool(m.is_winding_consistent),
            "volume_mm3": round(float(abs(m.volume)), 2),
            "min_z_mm": round(float(bb[0][2]), 4),
            "size_mm": [round(float(v), 2) for v in dims],
        }
        assert info["watertight"], f"Non-watertight STL: {stl.name}"
        assert info["winding_consistent"], f"Inconsistent winding: {stl.name}"
        results[stl.name] = info
    (REL / "mesh-validation.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


def main() -> int:
    mesh_report = verify_release_stls()

    COL_PETG = "#2D3640"
    COL_TPU = "#1FA2B0"
    COL_PIN = "#E6842A"
    COL_GAUGE = "#4D7399"
    COL_BOARD = "#EFEFE9"
    COL_ART = "#1B1D20"

    asm_items = [
        (load_gen("Coroplast_4mm_Fluted_Coupon"), COL_BOARD, 0.25),
        (load_gen("EdgeToEdge_ChArUco_Art_Ref"), COL_ART, 0.0),
        (load_gen("Corner_MicroLip_PETG"), COL_PETG, 0.0),
        (load_gen("Corner_MicroLip_TPU"), COL_TPU, 0.0),
        (load_gen("Flute_Rail_ZeroLip_PETG"), COL_PETG, 0.0),
        (load_gen("Flute_Rail_ZeroLip_TPU"), COL_TPU, 0.0),
        (load_gen("Snap_Pin_X_Joint"), COL_PIN, 0.0),
        (load_gen("Side_Rail_Blades_ZeroLip_PETG"), COL_PETG, 0.0),
        (load_gen("Snap_Pin_Y_Seated"), COL_PIN, 0.0),
    ]

    plate_items = [
        (load_gen("Plate_01_Flute_Rail_PETG"), COL_PETG, 0.0),
        (load_gen("Plate_01_Flute_Rail_TPU"), COL_TPU, 0.0),
        (load_gen("Plate_02_Side_Blade_Rail"), COL_PETG, 0.0),
        (load_gen("Plate_03_Corner_Cap_PETG"), COL_PETG, 0.0),
        (load_gen("Plate_03_Corner_Cap_TPU"), COL_TPU, 0.0),
        (load_gen("Plate_04_Snap_Pin_A"), COL_PIN, 0.0),
        (load_gen("Plate_04_Snap_Pin_B"), COL_PIN, 0.0),
        (load_gen("Plate_05_Flute_Fit_Gauge"), COL_GAUGE, 0.0),
    ]

    # Close-up of the flute fingers + micro-lip corner + board flutes (low angle!)
    flute_zoom_items = [
        (load_gen("Coroplast_4mm_Fluted_Coupon"), COL_BOARD, 0.30),
        (load_gen("Corner_MicroLip_PETG"), COL_PETG, 0.0),
        (load_gen("Corner_MicroLip_TPU"), COL_TPU, 0.0),
        (load_gen("Flute_Rail_ZeroLip_PETG"), COL_PETG, 0.0),
        (load_gen("Flute_Rail_ZeroLip_TPU"), COL_TPU, 0.0),
        (load_gen("Snap_Pin_X_Joint"), COL_PIN, 0.0),
    ]

    # Close-up of Snap Pin + Fit Gauge
    pin_m = tm.load_mesh(REL / "04-snap-joiner-pin.stl", force="mesh")
    gauge_m = tm.load_mesh(REL / "05-flute-fit-gauge.stl", force="mesh")
    pin_m.apply_translation([15.0, -20.0, 0.0])
    detail_items = [
        (gauge_m, COL_GAUGE, 0.0),
        (pin_m, COL_PIN, 0.0),
    ]

    canvas = Image.new("RGB", (1600, 1180), "#F7F8F6")
    draw = ImageDraw.Draw(canvas)
    f_title = get_bold_font(28)
    f_sub = get_bold_font(21)
    f_body = get_font(17)
    f_small = get_font(15)

    draw.text((28, 16), "FreeMoCap ChArUco Edge Frame — R002 Flush / In-Flute Test-Print Kit", font=f_title, fill="#1B2632")
    draw.text(
        (28, 52),
        "Zero-lip flute fingers + side spear-blades + 1.2 mm micro-lip corner A/B test | All parts print flat on Z=0 (~35 g total)",
        font=f_body,
        fill="#445566",
    )

    p1 = render_panel(asm_items, make_axes((0.36, -0.58, 0.73)), (760, 480))
    p2 = render_panel(plate_items, make_axes((0.18, -0.45, 0.87)), (760, 480))
    p3 = render_panel(flute_zoom_items, make_axes((-0.28, -0.82, 0.50)), (760, 460))
    p4 = render_panel(detail_items, make_axes((0.25, -0.62, 0.74)), (760, 460))

    panels = [
        (p1, 24, 96, "1. Assembled Corner on 4 mm Fluted Coroplast (2 mm Art Margin)", "0 mm Zero-Lip rails vs. 1.2 mm Micro-Lip corner; ChArUco squares stay 100% unobstructed"),
        (p2, 816, 96, "2. Complete 5-Piece Test-Print Plate (Flat on Z=0, 7.6 mm tall)", "Flute rail, side blade rail, micro-lip corner, 2x snap pins, and 4-step fit gauge"),
        (p3, 24, 646, "3. In-Flute Finger & Hidden Snap-Pin Alignment", "Tapered PETG cores + teal TPU grip ribs enter hollow flutes; orange pin locks inside bar"),
        (p4, 816, 646, "4. Flute Fit Gauge (2.8 / 3.0 / 3.2 / 3.4 mm) & Hidden Snap Pin", "1..4 tactile pips ID exact snug flute thickness; 29.6 mm pin clicks into outer catch windows"),
    ]

    for img, x, y, heading, caption in panels:
        draw.rectangle([x - 2, y - 2, x + img.width + 2, y + img.height + 2], outline="#D4DCE3", width=2)
        canvas.paste(img, (x, y + 32))
        draw.rectangle([x, y, x + img.width, y + 32], fill="#EAEFF3")
        draw.text((x + 12, y + 5), heading, font=f_sub, fill="#1E2D3B")
        draw.text((x + 8, y + img.height + 38), caption, font=f_small, fill="#495A6B")

    out_png = GEN / "charuco-frame-r002-preview.png"
    canvas.save(out_png)
    print(json.dumps(mesh_report, indent=2))
    print(f"SAVED_R002_PREVIEW {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
