"""Render annotated 4-panel preview for R004 slim-tack test kit and verify STLs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import trimesh as tm
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated" / "charuco-frame" / "r004"
REL = ROOT / "releases" / "charuco-frame" / "r004-test-kit"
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
        (load_gen("Slim_Side_Tack_1_PushIn"), COL_PIN, 0.0),
        (load_gen("Slim_Side_Tack_2_PushIn"), COL_PIN, 0.0),
        (load_gen("Slim_Side_Tack_3_Seated"), COL_PIN, 0.0),
    ]

    corner_zoom_items = [
        (load_gen("Coroplast_4mm_Fluted_Coupon"), COL_BOARD, 0.30),
        (load_gen("Flute_Rail_Seated"), COL_PETG, 0.0),
        (load_gen("Corner_Cap_Sliding_Y"), COL_CORNER, 0.0),
        (load_gen("Side_Rail_Seated"), COL_PETG, 0.0),
        (load_gen("Slim_Side_Tack_1_PushIn"), COL_PIN, 0.0),
        (load_gen("Slim_Side_Tack_2_PushIn"), COL_PIN, 0.0),
    ]

    gauge_m = tm.load_mesh(REL / "05-tongue-fit-gauge.stl", force="mesh")
    tack_m = tm.load_mesh(REL / "04-slim-side-tack.stl", force="mesh")
    tack_m.apply_translation([40.0, -14.0, 0.0])
    detail_items = [(gauge_m, COL_GAUGE, 0.0), (tack_m, COL_PIN, 0.0)]

    plate_items = [
        (load_gen("Plate_01_Flute_Rail"), COL_PETG, 0.0),
        (load_gen("Plate_02_Side_Rail"), COL_PETG, 0.0),
        (load_gen("Plate_03_Corner_Cap_FlippedFlat"), COL_CORNER, 0.0),
        (load_gen("Plate_04_Slim_Tack_1"), COL_PIN, 0.0),
        (load_gen("Plate_04_Slim_Tack_2"), COL_PIN, 0.0),
        (load_gen("Plate_04_Slim_Tack_3"), COL_PIN, 0.0),
        (load_gen("Plate_05_Tongue_Fit_Gauge"), COL_GAUGE, 0.0),
    ]

    canvas = Image.new("RGB", (1600, 1180), "#F7F8F6")
    draw = ImageDraw.Draw(canvas)
    f_title = get_bold_font(28)
    f_sub = get_bold_font(21)
    f_body = get_font(17)
    f_small = get_font(15)

    draw.text((28, 16), "FreeMoCap ChArUco Edge Frame — R004 Tight Trim + Slim Side Tack Kit", font=f_title, fill="#1B2632")
    draw.text(
        (28, 52),
        "Slim 1.4 x 2.35 mm flat support-free side tack (0.4 mm tip, 4.2 mm flush T-head) | Tight 5.4 x 5.5 mm edge trim",
        font=f_body,
        fill="#445566",
    )

    p1 = render_panel(asm_items, make_axes((0.36, -0.58, 0.73)), (760, 480))
    p2 = render_panel(corner_zoom_items, make_axes((-0.55, -0.62, 0.56)), (760, 480))
    p3 = render_panel(detail_items, make_axes((0.30, -0.64, 0.71)), (760, 460))
    p4 = render_panel(plate_items, make_axes((0.18, -0.45, 0.87)), (760, 460))

    panels = [
        (p1, 24, 96, "1. Tight 5.4 x 5.5 mm Frame + Slim Side Tacks on 4 mm Coroplast", "1.4 mm tack leaves 0.9 mm clearance per side inside 3.2 mm flute; zero face overlap"),
        (p2, 816, 96, "2. Single-Axis Corner Kinematics & Flush Micro-Tacks", "Corner slides straight in (+Y); slim 1.4 mm tacks push flush through 2.65 x 1.7 mm slots"),
        (p3, 24, 646, "3. Stout Tapered Flute Tongues & Slim Flat Side Tack (1.4 mm)", "Uniform 1.4 mm flat tack prints support-free; tapers to 0.4 mm x 0.5 mm chisel tip"),
        (p4, 816, 646, "4. Complete Flat Print Plate (Z=0, max 5.4 mm tall, ~11 g total)", "Fast ~15 min test print; stronger side rails with 1.85 mm PETG above & below tack slots"),
    ]

    for img, x, y, heading, caption in panels:
        draw.rectangle([x - 2, y - 2, x + img.width + 2, y + img.height + 2], outline="#D4DCE3", width=2)
        canvas.paste(img, (x, y + 32))
        draw.rectangle([x, y, x + img.width, y + 32], fill="#EAEFF3")
        draw.text((x + 12, y + 5), heading, font=f_sub, fill="#1E2D3B")
        draw.text((x + 8, y + img.height + 38), caption, font=f_small, fill="#495A6B")

    out_png = GEN / "charuco-frame-r004-preview.png"
    canvas.save(out_png)
    print(json.dumps(mesh_report, indent=2))
    print(f"SAVED_R004_PREVIEW {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
