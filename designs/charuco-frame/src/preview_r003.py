"""Render annotated 4-panel preview for tight R003 test kit and verify release STLs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import trimesh as tm
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated" / "charuco-frame" / "r003"
REL = ROOT / "releases" / "charuco-frame" / "r003-test-kit"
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
    COL_CORNER = "#3B4B5C"
    COL_PIN = "#E6842A"
    COL_GAUGE = "#1FA2B0"
    COL_BOARD = "#EFEFE9"
    COL_ART = "#1B1D20"

    asm_items = [
        (load_gen("Coroplast_4mm_Fluted_Coupon"), COL_BOARD, 0.28),
        (load_gen("EdgeToEdge_ChArUco_Art_Ref"), COL_ART, 0.0),
        (load_gen("Flute_Rail_Seated"), COL_PETG, 0.0),
        (load_gen("Corner_Cap_Sliding_Y"), COL_CORNER, 0.0),
        (load_gen("Side_Rail_Seated"), COL_PETG, 0.0),
        (load_gen("Side_Lock_Pin_1_PushIn"), COL_PIN, 0.0),
        (load_gen("Side_Lock_Pin_2_PushIn"), COL_PIN, 0.0),
        (load_gen("Side_Lock_Pin_3_Seated"), COL_PIN, 0.0),
    ]

    # Close-up of the single-axis corner assembly + push-through side pins
    corner_zoom_items = [
        (load_gen("Coroplast_4mm_Fluted_Coupon"), COL_BOARD, 0.30),
        (load_gen("Flute_Rail_Seated"), COL_PETG, 0.0),
        (load_gen("Corner_Cap_Sliding_Y"), COL_CORNER, 0.0),
        (load_gen("Side_Rail_Seated"), COL_PETG, 0.0),
        (load_gen("Side_Lock_Pin_1_PushIn"), COL_PIN, 0.0),
        (load_gen("Side_Lock_Pin_2_PushIn"), COL_PIN, 0.0),
    ]

    # Close-up of the stout smoothly tapered flute tongues on the Fit Gauge
    gauge_m = tm.load_mesh(REL / "05-tongue-fit-gauge.stl", force="mesh")
    pin_m = tm.load_mesh(REL / "04-push-lock-pin.stl", force="mesh")
    pin_m.apply_translation([42.0, -14.0, 0.0])
    tongue_zoom_items = [
        (gauge_m, COL_GAUGE, 0.0),
        (pin_m, COL_PIN, 0.0),
    ]

    plate_items = [
        (load_gen("Plate_01_Flute_Rail"), COL_PETG, 0.0),
        (load_gen("Plate_02_Side_Rail"), COL_PETG, 0.0),
        (load_gen("Plate_03_Corner_Cap_FlippedFlat"), COL_CORNER, 0.0),
        (load_gen("Plate_04_Push_Pin_1"), COL_PIN, 0.0),
        (load_gen("Plate_04_Push_Pin_2"), COL_PIN, 0.0),
        (load_gen("Plate_04_Push_Pin_3"), COL_PIN, 0.0),
        (load_gen("Plate_05_Tongue_Fit_Gauge"), COL_GAUGE, 0.0),
    ]

    canvas = Image.new("RGB", (1600, 1180), "#F7F8F6")
    draw = ImageDraw.Draw(canvas)
    f_title = get_bold_font(28)
    f_sub = get_bold_font(21)
    f_body = get_font(17)
    f_small = get_font(15)

    draw.text((28, 16), "FreeMoCap ChArUco Edge Frame — R003 Tight Flush Test-Print Kit", font=f_title, fill="#1B2632")
    draw.text(
        (28, 52),
        "Slim 5.4 x 5.5 mm trim (0.7 mm proud/face, 0 mm lip) | Single-axis corner + stout tapered tongues + push-through side lock pins",
        font=f_body,
        fill="#445566",
    )

    p1 = render_panel(asm_items, make_axes((0.36, -0.58, 0.73)), (760, 480))
    p2 = render_panel(corner_zoom_items, make_axes((-0.55, -0.62, 0.56)), (760, 480))
    p3 = render_panel(tongue_zoom_items, make_axes((0.30, -0.64, 0.71)), (760, 460))
    p4 = render_panel(plate_items, make_axes((0.18, -0.45, 0.87)), (760, 460))

    panels = [
        (p1, 24, 96, "1. Tight 5.4 x 5.5 mm Frame on 4 mm Fluted Coroplast", "Bevels straight down to the 4 mm board face (0.0 mm overlap; 1.5 mm art margin clear)"),
        (p2, 816, 96, "2. Single-Axis Corner Kinematics & Push-Through Side Lock Pins", "Corner slides straight into flutes (+Y) with smooth Leg Y; orange pins push in (+X) to lock"),
        (p3, 24, 646, "3. Stout Tapered Flute Tongues (2.8 / 3.1 / 3.4 mm) & Lock Pin", "Wide flared roots taper smoothly in width & thickness; flush-head barbed side pin"),
        (p4, 816, 646, "4. Complete Flat Print Plate (Z=0, max 5.4 mm tall, ~13 g total)", "Corner flipped flat so half-laps rest on bed; fast ~15-20 min test print"),
    ]

    for img, x, y, heading, caption in panels:
        draw.rectangle([x - 2, y - 2, x + img.width + 2, y + img.height + 2], outline="#D4DCE3", width=2)
        canvas.paste(img, (x, y + 32))
        draw.rectangle([x, y, x + img.width, y + 32], fill="#EAEFF3")
        draw.text((x + 12, y + 5), heading, font=f_sub, fill="#1E2D3B")
        draw.text((x + 8, y + img.height + 38), caption, font=f_small, fill="#495A6B")

    out_png = GEN / "charuco-frame-r003-preview.png"
    canvas.save(out_png)
    print(json.dumps(mesh_report, indent=2))
    print(f"SAVED_R003_PREVIEW {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
