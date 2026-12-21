"""Build a 5-station interactive FreeCAD storyboard demonstrating the R074 TPU T-nut cradle plan.

Stations laid out left-to-right for immediate close-up inspection and screenshots:
  01 Close-Up Single Port (Pre-Loaded + Rail Sliding In with +0.40 mm lip clearance)
  02 Close-Up Single Port (Rail Seated + Bolt Tightened, compressing 0.40 mm TPU standoff tips)
  03 Full Snapped Corner (All 12 T-Nuts Pre-Loaded & Held Square in 24 TPU Cradles, No Rails Yet)
  04 Full Snapped Corner (All 3 Translucent 80/20 Rails Sliding In Over Pre-Loaded T-Nuts)
  05 Full Assembled Corner (Rails Bottomed Against 4-Lug Plugs + All 12 Fasteners Clamped)
"""
from __future__ import annotations

import sys
from pathlib import Path
from zipfile import ZipFile
import FreeCAD as App
import Part

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "designs/enclosure"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import build as r074
from shared.hardware_8020 import RAIL_SLOT_LIP, load_rail_2020, place_fastener

V = App.Vector
OUT = ROOT / "generated/enclosure/r074-tnut-cradle-corners"
OUT.mkdir(parents=True, exist_ok=True)
STORYBOARD_FCSTD = OUT / "r074-tnut-cradle-storyboard.FCStd"


def _add(doc, grp, name: str, shape: Part.Shape, shift: App.Vector | None = None):
    obj = doc.addObject("Part::Feature", name)
    s = shape.copy()
    if shift is not None:
        s.translate(shift)
    obj.Shape = s
    grp.addObject(obj)
    return obj


def _label(doc, grp, name: str, text: list[str], pos: App.Vector):
    lbl = doc.addObject("App::AnnotationLabel", name)
    lbl.LabelText = text
    lbl.BasePosition = pos
    lbl.TextPosition = pos + V(0, 0, 10)
    grp.addObject(lbl)
    return lbl


def build_storyboard():
    outer_petg, outer_tpu, outer_mounts = r074.make_outer_corner()
    inner_petg, inner_tpu, inner_mounts = r074.make_inner_corner()

    # Official 80/20 20-2020 rails (75 mm stub lengths for crisp framing)
    rail_stock = load_rail_2020(75.0)
    rail_z = rail_stock.copy(); rail_z.translate(V(10.0, 10.0, r074.RAIL))
    rail_x = rail_stock.copy(); rail_x.rotate(V(), V(0, 1, 0), 90.0); rail_x.translate(V(r074.RAIL, 10.0, 10.0))
    rail_y = rail_stock.copy(); rail_y.rotate(V(), V(1, 0, 0), -90.0); rail_y.translate(V(10.0, r074.RAIL, 10.0))
    rails = [rail_x, rail_y, rail_z]

    # Build BOTH pre-loaded (z = 1.92 mm, propped +0.42 mm above 1.50 mm lip!) and clamped (z = 1.50 mm) fastener sets
    pre_screws, pre_tnuts = [], []
    clamped_screws, clamped_tnuts = [], []
    for mounts, seat_u in ((outer_mounts, r074.OUTER_SEAT_TOTAL), (inner_mounts, r074.INNER_SEAT_TOTAL)):
        for name, _, p, inward, rail_ax in mounts:
            sc_pre, tn_pre = place_fastener(p, inward, rail_ax, seat_mm=seat_u, lip_mm=r074.TNUT_STANDOFF_H + 0.02)
            sc_cl, tn_cl = place_fastener(p, inward, rail_ax, seat_mm=2.45, lip_mm=RAIL_SLOT_LIP)
            pre_screws.append((name, sc_pre))
            pre_tnuts.append((name, tn_pre))
            clamped_screws.append((name, sc_cl))
            clamped_tnuts.append((name, tn_cl))

    # Isolated single-port cutaway slice around Outer_RailX_BotZ (X=38, Y=10, Z=0) for unobstructed close-up!
    # Cut box: X in [29, 47], Y in [-1, 20], Z in [-6, 12]
    slice_box = Part.makeBox(18.0, 21.0, 18.0, V(29.0, -1.0, -6.0))
    port_petg = outer_petg.common(slice_box)
    port_tpu = outer_tpu.common(slice_box)
    # Shift single port so screw center (38, 10, 0) sits right at (0, 0, 0)
    to_origin = V(-38.0, -10.0, 0.0)
    port_petg.translate(to_origin)
    port_tpu.translate(to_origin)

    # Short 35 mm translucent rail segment for the close-up stations
    short_rail = load_rail_2020(36.0)
    short_rail.rotate(V(), V(0, 1, 0), 90.0)  # along +X, Y in [-10,10], Z in [0,20]
    short_rail.translate(V(0.0, 0.0, 10.0))

    doc = App.newDocument("R074_TNut_Cradle_Storyboard")

    # ------------------------------------------------------------------
    # STATION 1 (X = 0): CLOSE-UP SINGLE PORT — PRE-LOADED & RAIL SLIDING IN!
    # ------------------------------------------------------------------
    g1 = doc.addObject("App::DocumentObjectGroup", "01_CloseUp_PreLoaded_RailSlidingIn")
    g1.Label = "01 CLOSE-UP: Pre-Loaded T-Nut + Rail Sliding In (+0.40 mm gap!)"
    _add(doc, g1, "S1_Port_Outer_PETG", port_petg)
    _add(doc, g1, "S1_Port_Outer_TPU95A", port_tpu)
    _add(doc, g1, "S1_Screw_PreLoaded", pre_screws[0][1], to_origin)
    _add(doc, g1, "S1_TNut_PreLoaded", pre_tnuts[0][1], to_origin)
    # Place 80/20 rail starting right at X = +1.5 mm (halfway gliding under the propped T-nut & over the +X TPU fin!)
    _add(doc, g1, "S1_Rail_8020_SlidingIn", short_rail, V(1.5, 0.0, 0.0))
    _label(
        doc, g1, "S1_Label",
        ["1. PRE-LOAD + RAIL SLIDE-IN", "1.90 mm TPU standoffs hold T-nut +0.40 mm above 1.50 mm rail lip", "4.64 mm TPU fins fit inside 5.26 mm rail slot & prevent spin"],
        V(0.0, 0.0, 24.0),
    )

    # ------------------------------------------------------------------
    # STATION 2 (X = +62): CLOSE-UP SINGLE PORT — SEATED & BOLT TIGHTENED!
    # ------------------------------------------------------------------
    g2 = doc.addObject("App::DocumentObjectGroup", "02_CloseUp_Clamped_Tight")
    g2.Label = "02 CLOSE-UP: Bolt Tightened (T-Nut Clamped Metal-to-Metal)"
    s2 = V(62.0, 0.0, 0.0)
    _add(doc, g2, "S2_Port_Outer_PETG", port_petg, s2)
    _add(doc, g2, "S2_Port_Outer_TPU95A", port_tpu, s2)
    _add(doc, g2, "S2_Screw_Clamped", clamped_screws[0][1], to_origin + s2)
    _add(doc, g2, "S2_TNut_Clamped", clamped_tnuts[0][1], to_origin + s2)
    _add(doc, g2, "S2_Rail_8020_Seated", short_rail, s2 + V(-18.0, 0.0, 0.0))
    _label(
        doc, g2, "S2_Label",
        ["2. TIGHTEN M5x8 BOLT", "T-nut pulls to z=1.50 mm metal-to-metal against aluminum lip", "Only 0.40 mm soft TPU pillow tips compress (1.83 mm^3)"],
        s2 + V(0.0, 0.0, 24.0),
    )

    # ------------------------------------------------------------------
    # STATION 3 (X = +155): FULL SNAPPED CORNER — ALL 12 T-NUTS PRE-LOADED!
    # ------------------------------------------------------------------
    g3 = doc.addObject("App::DocumentObjectGroup", "03_Snapped_PreLoaded_Corner")
    g3.Label = "03 STEP 1+2: Snap Inner & Outer With All 12 T-Nuts Pre-Loaded"
    s3 = V(145.0, -10.0, 0.0)
    _add(doc, g3, "S3_Outer_PETG", outer_petg, s3)
    _add(doc, g3, "S3_Outer_TPU95A", outer_tpu, s3)
    _add(doc, g3, "S3_Inner_PETG", inner_petg, s3)
    _add(doc, g3, "S3_Inner_TPU95A", inner_tpu, s3)
    for name, sc in pre_screws:
        _add(doc, g3, f"S3_Screw_{name}", sc, s3)
    for name, tn in pre_tnuts:
        _add(doc, g3, f"S3_TNut_{name}", tn, s3)
    _label(
        doc, g3, "S3_Label",
        ["3. SNAP CORNERS TOGETHER", "All 12 T-nuts pre-loaded & held square", "Ready to accept all 3 rails smoothly"],
        s3 + V(25.0, 25.0, 62.0),
    )

    # ------------------------------------------------------------------
    # STATION 4 (X = +280): ALL 3 RAILS SLIDING IN OVER PRE-LOADED T-NUTS!
    # ------------------------------------------------------------------
    g4 = doc.addObject("App::DocumentObjectGroup", "04_Rails_Sliding_In")
    g4.Label = "04 STEP 3: Slide All 3 80/20 Rails Straight In"
    s4 = V(270.0, -10.0, 0.0)
    _add(doc, g4, "S4_Outer_PETG", outer_petg, s4)
    _add(doc, g4, "S4_Outer_TPU95A", outer_tpu, s4)
    _add(doc, g4, "S4_Inner_PETG", inner_petg, s4)
    _add(doc, g4, "S4_Inner_TPU95A", inner_tpu, s4)
    for name, sc in pre_screws:
        _add(doc, g4, f"S4_Screw_{name}", sc, s4)
    for name, tn in pre_tnuts:
        _add(doc, g4, f"S4_TNut_{name}", tn, s4)
    # Rails partway in (+16 mm along each rail axis!)
    _add(doc, g4, "S4_Rail_8020_X", rail_x, s4 + V(16.0, 0.0, 0.0))
    _add(doc, g4, "S4_Rail_8020_Y", rail_y, s4 + V(0.0, 16.0, 0.0))
    _add(doc, g4, "S4_Rail_8020_Z", rail_z, s4 + V(0.0, 0.0, 16.0))
    _label(
        doc, g4, "S4_Label",
        ["4. SLIDE RAILS IN (+16 mm shown)", "Rails glide right over all 12 propped T-nuts", "Zero catching, zero spinning"],
        s4 + V(25.0, 25.0, 118.0),
    )

    # ------------------------------------------------------------------
    # STATION 5 (X = +415): SEATED & CLAMPED COMPLETE CORNER!
    # ------------------------------------------------------------------
    g5 = doc.addObject("App::DocumentObjectGroup", "05_Seated_And_Clamped")
    g5.Label = "05 STEP 4: Rails Bottomed on 4-Lug Plugs & 12 Bolts Tightened"
    s5 = V(405.0, -10.0, 0.0)
    _add(doc, g5, "S5_Outer_PETG", outer_petg, s5)
    _add(doc, g5, "S5_Outer_TPU95A", outer_tpu, s5)
    _add(doc, g5, "S5_Inner_PETG", inner_petg, s5)
    _add(doc, g5, "S5_Inner_TPU95A", inner_tpu, s5)
    for name, sc in clamped_screws:
        _add(doc, g5, f"S5_Screw_{name}", sc, s5)
    for name, tn in clamped_tnuts:
        _add(doc, g5, f"S5_TNut_{name}", tn, s5)
    for i, r in enumerate(rails, 1):
        _add(doc, g5, f"S5_Rail_8020_{i}", r, s5)
    _label(
        doc, g5, "S5_Label",
        ["5. SEATED & TIGHTENED", "Rails seated on 4-lug 80/20 plugs", "All 12 M5x8 bolts clamped flush"],
        s5 + V(25.0, 25.0, 102.0),
    )

    doc.recompute()
    doc.saveAs(STORYBOARD_FCSTD.as_posix())
    App.closeDocument(doc.Name)
    with ZipFile(STORYBOARD_FCSTD) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None
    print(f"Saved verified 5-station storyboard: {STORYBOARD_FCSTD}")


if __name__ == "__main__":
    build_storyboard()
