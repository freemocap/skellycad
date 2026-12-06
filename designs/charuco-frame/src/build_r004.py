"""Build the R004 tight-profile test-print kit with slim flat push-through side tacks.

R004 keeps the tight 5.4 x 5.5 mm flush profile, single-axis corner kinematics,
and stout tapered flute tongues from R003, and replaces the bulky 4.5 x 2.1 mm
side pin with a sleek, flat-printable 1.4 mm thick x 2.35 mm wide micro-blade
tack (zero supports, 0.9 mm clearance per side inside 4 mm Coroplast flutes).

Outputs:
- Native FreeCAD assembly: generated/charuco-frame/r004/charuco-frame-r004-test-kit.FCStd
- Print-ready STLs (grounded Z=0, mm): releases/charuco-frame/r004-test-kit/
"""

from __future__ import annotations

import hashlib
import json
import sys
import zipfile
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated" / "charuco-frame" / "r004"
REL = ROOT / "releases" / "charuco-frame" / "r004-test-kit"

# ---------------------------------------------------------------------------
# Parametric dimensions (all in mm)
# ---------------------------------------------------------------------------
BOARD_T = 4.0
FLUTE_CAVITY_H = 3.2
FLUTE_PITCH = 4.0

# Tight low-profile trim cross-section
TRIM_T = 5.4               # 0.7 mm proud per face
Z_MID = TRIM_T / 2.0       # 2.7 mm
TRIM_W = 5.5               # 5.5 mm wide outward from board edge (Y in [-5.5, 0])
CHAMFER_OUTER = 1.0
CHAMFER_INNER = 0.7

# Test piece lengths
TEST_RAIL_LEN = 80.0
CORNER_LEG_LEN = 48.0
LAP_LEN = 11.0
LAP_CLEAR = 0.15

# Y-sliding half-lap X-lock lug/pocket (Leg X <-> Flute Rail)
LUG_X0 = 3.5
LUG_X1 = 7.5
LUG_Y0 = -3.4
LUG_Y1 = -1.6

# Slim flat Push-Through Side Tack (uniform 1.4 mm thick, prints flat Z=0, ZERO supports!)
PIN_T = 1.4                # thin flat blade -> 0.9 mm clearance per side inside 3.2 mm flute!
PIN_SLOT_W = 2.65          # slim slot (leaves plenty of meat in the 5.4 x 5.5 mm rail!)
PIN_SLOT_H = PIN_T + 0.30  # 1.70 mm -> leaves 1.85 mm solid PETG above & below slot!
PIN_HEAD_SLOT_W = 4.50     # flush T-head counterbore width
PIN_HEAD_D = 1.30          # flush counterbore depth from outer edge (Y = -5.5 .. -4.2)

PIN_CLEAR = 0.15
PIN_SHANK_W = 2.35         # snug 0.15 mm/side fit inside 2.65 mm rail slot
PIN_NECK_W = 1.85          # narrow neck behind micro-barb
PIN_BARB_W = 2.45          # passes freely through 2.65 mm slot, catches inside Coroplast wall
PIN_TIP_W = 0.40           # crisp slender piercing point
PIN_PENETRATION = 6.5      # reaches 6.5 mm into outer Coroplast flute
PIN_TOTAL_LEN = TRIM_W + PIN_PENETRATION  # 12.0 mm total

# Stout smoothly tapered flute tongues
TONGUE_LEN = 11.0
TONGUE_BASE_W = 3.6
TONGUE_ROOT_W = 2.8
TONGUE_TIP_W = 1.4
TONGUE_ROOT_H = 3.15
TONGUE_TIP_H = 1.6
GAUGE_ROOT_HEIGHTS = [2.8, 3.1, 3.4]


# ---------------------------------------------------------------------------
# Geometry builders
# ---------------------------------------------------------------------------
def _face_yz(pts_yz: list[tuple[float, float]], x: float = 0.0) -> Part.Face:
    vecs = [App.Vector(x, y, z) for y, z in pts_yz]
    vecs.append(vecs[0])
    return Part.Face(Part.makePolygon(vecs))


def _face_xy(pts_xy: list[tuple[float, float]], z: float = 0.0) -> Part.Face:
    vecs = [App.Vector(x, y, z) for x, y in pts_xy]
    vecs.append(vecs[0])
    return Part.Face(Part.makePolygon(vecs))


def _rounded_rect_xz_wire(xc: float, y: float, w: float, h: float, r: float) -> Part.Wire:
    hw, hh = w / 2.0, h / 2.0
    r = min(r, hw * 0.85, hh * 0.85)
    pts = [
        (xc - hw + r, Z_MID - hh),
        (xc + hw - r, Z_MID - hh),
        (xc + hw, Z_MID - hh + r),
        (xc + hw, Z_MID + hh - r),
        (xc + hw - r, Z_MID + hh),
        (xc - hw + r, Z_MID + hh),
        (xc - hw, Z_MID + hh - r),
        (xc - hw, Z_MID - hh + r),
    ]
    vecs = [App.Vector(x, y, z) for x, z in pts]
    vecs.append(vecs[0])
    return Part.makePolygon(vecs)


def trim_profile_yz() -> list[tuple[float, float]]:
    w, t, co, ci = TRIM_W, TRIM_T, CHAMFER_OUTER, CHAMFER_INNER
    return [
        (-w + co, 0.0),
        (-ci, 0.0),
        (0.0, ci),
        (0.0, t - ci),
        (-ci, t),
        (-w + co, t),
        (-w, t - co),
        (-w, co),
    ]


def build_tapered_tongue(x_center: float, root_h: float = TONGUE_ROOT_H, root_w: float = TONGUE_ROOT_W) -> Part.Shape:
    base_h = min(max(root_h + 0.35, 3.3), BOARD_T - 0.1)
    base_w = root_w + 0.9
    mid_h = root_h * 0.96
    mid_w = root_w * 0.92
    tip_h = min(TONGUE_TIP_H, root_h * 0.58)
    tip_w = min(TONGUE_TIP_W, root_w * 0.55)

    stations = [
        (-0.6, base_w, base_h, 0.55),
        (0.0, base_w, base_h, 0.55),
        (1.6, root_w, root_h, 0.50),
        (6.2, mid_w, mid_h, 0.48),
        (TONGUE_LEN - 1.2, tip_w * 1.18, tip_h * 1.18, 0.42),
        (TONGUE_LEN, tip_w * 0.72, tip_h * 0.72, 0.30),
    ]
    wires = [_rounded_rect_xz_wire(x_center, y, w, h, r) for y, w, h, r in stations]
    return Part.makeLoft(wires, True, True).removeSplitter()


def build_pin_slot_cutter(x_center: float) -> Part.Shape:
    """Cut the slim 2.65 x 1.70 mm slot + flush 4.50 x 1.70 mm outer T-head recess."""
    z0 = Z_MID - PIN_SLOT_H / 2.0
    slot = Part.makeBox(
        PIN_SLOT_W,
        TRIM_W + 2.0,
        PIN_SLOT_H,
        App.Vector(x_center - PIN_SLOT_W / 2.0, -TRIM_W - 1.0, z0),
    )
    cb = Part.makeBox(
        PIN_HEAD_SLOT_W,
        PIN_HEAD_D + 1.0,
        PIN_SLOT_H,
        App.Vector(x_center - PIN_HEAD_SLOT_W / 2.0, -TRIM_W - 1.0, z0),
    )
    return slot.fuse(cb).removeSplitter()


def build_slim_tack() -> Part.Shape:
    """Build one slim flat 1.4 mm thick T-head side tack / micro-blade.

    Sits completely flat on its bottom face (zero overhang, prints support-free!).
    Tapers smoothly in XY to a 0.40 mm point and gently on the upper face near
    the tip (1.4 -> 0.5 mm) for clean entry into the Coroplast outer flute.
    """
    hh_w = (PIN_HEAD_SLOT_W - 2.0 * PIN_CLEAR) / 2.0  # 2.10 mm -> 4.20 mm wide T-head
    hs = PIN_SHANK_W / 2.0                            # 1.175 mm
    hn = PIN_NECK_W / 2.0                             # 0.925 mm
    hb = PIN_BARB_W / 2.0                             # 1.225 mm (< 1.325 slot half!)
    ht = PIN_TIP_W / 2.0                              # 0.20 mm

    y_head0 = -TRIM_W + 0.05                          # -5.45 (flush!)
    y_head1 = -TRIM_W + PIN_HEAD_D - PIN_CLEAR        # -4.35
    y_barb = 2.4                                      # hooks just inside 0.4 mm side wall
    y_tip = PIN_PENETRATION                           # +6.5 mm

    pts_xy = [
        (-hh_w, y_head0),
        (hh_w, y_head0),
        (hh_w, y_head1),
        (hs, y_head1),
        (hs, 0.2),
        (hn, 1.8),
        (hb, y_barb),
        (ht, y_tip),
        (-ht, y_tip),
        (-hb, y_barb),
        (-hn, 1.8),
        (-hs, 0.2),
        (-hs, y_head1),
        (-hh_w, y_head1),
    ]
    z0 = Z_MID - PIN_T / 2.0
    tack = _face_xy(pts_xy, z0).extrude(App.Vector(0, 0, PIN_T))

    # Gentle top-face chisel bevel over last 3.5 mm (bottom stays 100% flat on bed!)
    z_top = z0 + PIN_T
    taper_y0 = y_barb + 0.5
    up_cut = _face_yz(
        [(taper_y0, z_top), (y_tip + 1.0, z_top + 2.0), (y_tip + 1.0, z0 + 0.45), (y_tip, z0 + 0.50)],
        x=-5.0,
    ).extrude(App.Vector(10.0, 0, 0))
    return tack.cut(up_cut).removeSplitter()


def _apply_flute_rail_half_lap(body: Part.Shape, x_end: float, side: str) -> Part.Shape:
    if side == "left":
        x0, x1 = -1.0, LAP_LEN
        lx0, lx1 = LUG_X0, LUG_X1
    else:
        x0, x1 = x_end - LAP_LEN, x_end + 1.0
        lx0, lx1 = x_end - LUG_X1, x_end - LUG_X0

    top_cut = Part.makeBox(x1 - x0, TRIM_W + 4.0, TRIM_T, App.Vector(x0, -TRIM_W - 2.0, Z_MID))
    body = body.cut(top_cut)

    pocket = Part.makeBox(
        lx1 - lx0,
        LUG_Y1 - (-TRIM_W - 1.0),
        Z_MID - 0.9 + 0.5,
        App.Vector(lx0, -TRIM_W - 1.0, 0.9),
    )
    return body.cut(pocket).removeSplitter()


def build_flute_rail(length: float, tongue_xs: list[float]) -> Part.Shape:
    body = _face_yz(trim_profile_yz(), x=0.0).extrude(App.Vector(length, 0, 0))
    body = _apply_flute_rail_half_lap(body, 0.0, "left")
    body = _apply_flute_rail_half_lap(body, length, "right")
    for tx in tongue_xs:
        body = body.fuse(build_tapered_tongue(tx))
    return body.removeSplitter()


def build_side_rail(length: float, pin_xs: list[float]) -> Part.Shape:
    body = _face_yz(trim_profile_yz(), x=0.0).extrude(App.Vector(length, 0, 0))
    c_left = Part.makeBox(LAP_LEN + 1.0, TRIM_W + 4.0, TRIM_T, App.Vector(-1.0, -TRIM_W - 2.0, Z_MID))
    c_right = Part.makeBox(LAP_LEN + 1.0, TRIM_W + 4.0, TRIM_T, App.Vector(length - LAP_LEN, -TRIM_W - 2.0, Z_MID))
    body = body.cut(c_left).cut(c_right)

    for px in [LAP_LEN / 2.0, length - LAP_LEN / 2.0] + list(pin_xs):
        body = body.cut(build_pin_slot_cutter(px))
    return body.removeSplitter()


def build_corner_cap() -> Part.Shape:
    leg_end = CORNER_LEG_LEN
    start = -TRIM_W - 2.0
    ext = leg_end - start

    leg_x = _face_yz(trim_profile_yz(), x=start).extrude(App.Vector(ext, 0, 0))
    leg_y = leg_x.copy()
    leg_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)

    big = 150.0
    keep_x = _face_xy([(-big, -big), (big, -big), (big, big)], -10.0).extrude(App.Vector(0, 0, 30.0))
    keep_y = _face_xy([(-big, -big), (big, big), (-big, big)], -10.0).extrude(App.Vector(0, 0, 30.0))
    corner = leg_x.common(keep_x).fuse(leg_y.common(keep_y)).removeSplitter()

    nose_sum = -8.0
    nose_cut = _face_xy([(-big, -big), (nose_sum + big, -big), (-big, nose_sum + big)], -10.0).extrude(
        App.Vector(0, 0, 30.0)
    )
    corner = corner.cut(nose_cut).removeSplitter()

    # Leg X upper half-lap + locking lug
    lap_x0 = leg_end - LAP_LEN
    bot_cut_x = Part.makeBox(
        LAP_LEN + 1.0, TRIM_W + 4.0, Z_MID + LAP_CLEAR + 1.0, App.Vector(lap_x0, -TRIM_W - 2.0, -1.0)
    )
    corner = corner.cut(bot_cut_x)
    lug_x = Part.makeBox(
        (LUG_X1 - LUG_X0) - 2.0 * LAP_CLEAR,
        (LUG_Y1 - LUG_Y0) - 2.0 * LAP_CLEAR,
        (Z_MID - 0.9) - LAP_CLEAR + 0.5,
        App.Vector(lap_x0 + LUG_X0 + LAP_CLEAR, LUG_Y0 + LAP_CLEAR, 0.9 + LAP_CLEAR),
    )
    corner = corner.fuse(lug_x)

    # Leg Y upper half-lap + slim push-tack slots (no fixed inward spikes!)
    lap_y0 = leg_end - LAP_LEN
    bot_cut_y = Part.makeBox(
        TRIM_W + 4.0, LAP_LEN + 1.0, Z_MID + LAP_CLEAR + 1.0, App.Vector(-TRIM_W - 2.0, lap_y0, -1.0)
    )
    corner = corner.cut(bot_cut_y)

    for py in (18.0, leg_end - LAP_LEN / 2.0):
        slot_y = build_pin_slot_cutter(py)
        slot_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)
        corner = corner.cut(slot_y)

    # 2 stout tapered flute tongues on Leg X (+Y)
    for tx in (10.0, 26.0):
        corner = corner.fuse(build_tapered_tongue(tx))

    return corner.removeSplitter()


def build_tongue_fit_gauge() -> Part.Shape:
    length = 54.0
    body = _face_yz(trim_profile_yz(), x=0.0).extrude(App.Vector(length, 0, 0))
    for idx, rh in enumerate(GAUGE_ROOT_HEIGHTS):
        xc = 11.0 + idx * 16.0
        body = body.fuse(build_tapered_tongue(xc, root_h=rh, root_w=TONGUE_ROOT_W))
        n_pips = idx + 1
        for p in range(n_pips):
            px = xc + (p - (n_pips - 1) / 2.0) * 2.0
            pip = Part.makeCylinder(0.65, 0.55, App.Vector(px, -TRIM_W / 2.0, TRIM_T - 0.1))
            body = body.fuse(pip)
    return body.removeSplitter()


def build_corrugated_board_coupon(width: float = 136.0, height: float = 136.0) -> Part.Shape:
    z0 = Z_MID - BOARD_T / 2.0
    skin_t, rib_t = 0.4, 0.4
    outer = Part.makeBox(width, height, BOARD_T, App.Vector(0.0, 0.0, z0))
    flutes = []
    cav_w = FLUTE_PITCH - rib_t
    x = rib_t
    while x + cav_w <= width - rib_t + 1e-6:
        flutes.append(Part.makeBox(cav_w, height + 2.0, FLUTE_CAVITY_H, App.Vector(x, -1.0, z0 + skin_t)))
        x += FLUTE_PITCH
    if flutes:
        outer = outer.cut(Part.makeCompound(flutes))
    return outer


def _add_part(doc, group, name: str, shape: Part.Shape, color: tuple[float, float, float], transparency: int = 0):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    if group is not None:
        group.addObject(obj)
    if getattr(obj, "ViewObject", None) is not None:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transparency
        obj.ViewObject.LineWidth = 1.0
    return obj


def _export_stl(shape: Part.Shape, path: Path, deflection: float = 0.03):
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=deflection, AngularDeflection=0.2, Relative=False)
    m.write(str(path))


def _ground_z0(shape: Part.Shape) -> Part.Shape:
    s = shape.copy()
    bb = s.BoundBox
    s.translate(App.Vector(-bb.XMin, -bb.YMin, -bb.ZMin))
    return s


def main() -> int:
    GEN.mkdir(parents=True, exist_ok=True)
    REL.mkdir(parents=True, exist_ok=True)
    mesh_dir = GEN / "meshes"
    mesh_dir.mkdir(exist_ok=True)

    COL_PETG = (0.16, 0.19, 0.23)
    COL_CORNER = (0.22, 0.28, 0.34)
    COL_PIN = (0.90, 0.52, 0.16)
    COL_GAUGE = (0.20, 0.56, 0.62)
    COL_BOARD = (0.95, 0.95, 0.93)
    COL_ART = (0.11, 0.11, 0.12)

    flute_rail = build_flute_rail(TEST_RAIL_LEN, [17.0, 33.0, 49.0, 65.0])
    side_rail = build_side_rail(TEST_RAIL_LEN, [40.0])
    corner_cap = build_corner_cap()
    slim_tack = build_slim_tack()
    fit_gauge = build_tongue_fit_gauge()

    for name, sh in [
        ("flute_rail", flute_rail),
        ("side_rail", side_rail),
        ("corner_cap", corner_cap),
        ("slim_tack", slim_tack),
        ("fit_gauge", fit_gauge),
    ]:
        assert sh.isValid() and sh.Volume > 0, f"Invalid solid: {name}"

    # Verify zero overlap across all seated joints & slim tack
    fr_seated = flute_rail.copy()
    fr_seated.translate(App.Vector(CORNER_LEG_LEN - LAP_LEN, 0.0, 0.0))
    ov_corner_flute = corner_cap.common(fr_seated).Volume
    assert ov_corner_flute < 1e-3, f"Corner/FluteRail overlap: {ov_corner_flute}"

    sr_seated = side_rail.copy()
    sr_seated.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -90.0)
    sr_seated.translate(App.Vector(0.0, CORNER_LEG_LEN - LAP_LEN + TEST_RAIL_LEN, 0.0))
    ov_corner_side = corner_cap.common(sr_seated).Volume
    assert ov_corner_side < 1e-3, f"Corner/SideRail overlap: {ov_corner_side}"

    tack_at_lap = slim_tack.copy()
    tack_at_lap.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -90.0)
    tack_at_lap.translate(App.Vector(0.0, CORNER_LEG_LEN - LAP_LEN / 2.0, 0.0))
    ov_pin_corner = tack_at_lap.common(corner_cap).Volume
    ov_pin_side = tack_at_lap.common(sr_seated).Volume
    assert ov_pin_corner < 1e-3, f"Tack/Corner overlap: {ov_pin_corner}"
    assert ov_pin_side < 1e-3, f"Tack/SideRail overlap: {ov_pin_side}"

    # Export print-ready STLs (grounded Z=0, mm)
    corner_print = corner_cap.copy()
    corner_print.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 0, 0), 180.0)

    _export_stl(_ground_z0(flute_rail), REL / "01-flute-rail-tight-80mm.stl")
    _export_stl(_ground_z0(side_rail), REL / "02-side-rail-tight-80mm.stl")
    _export_stl(_ground_z0(corner_print), REL / "03-corner-cap-tight-48mm.stl")
    _export_stl(_ground_z0(slim_tack), REL / "04-slim-side-tack.stl")
    _export_stl(_ground_z0(fit_gauge), REL / "05-tongue-fit-gauge.stl")

    try:
        import FreeCADGui as Gui
        from PySide import QtWidgets
        Gui.showMainWindow()
        Gui.getMainWindow().hide()
        QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
    except Exception:
        pass

    doc = App.newDocument("ChArUco_Frame_R004_Tight_SlimTack")

    # Group 1: Assembled Corner Demo
    grp_asm = doc.addObject("App::DocumentObjectGroup", "Tight_Corner_Assembly")
    board_coupon = build_corrugated_board_coupon(136.0, 136.0)
    _add_part(doc, grp_asm, "Coroplast_4mm_Fluted_Coupon", board_coupon, COL_BOARD, transparency=35)

    art_margin, sq = 1.5, 33.25
    art_squares = [
        Part.makeBox(sq, sq, 0.12, App.Vector(art_margin + c * sq, art_margin + r * sq, Z_MID + BOARD_T / 2.0))
        for r in range(4)
        for c in range(4)
        if (r + c) % 2 == 0
    ]
    _add_part(doc, grp_asm, "EdgeToEdge_ChArUco_Art_Ref", Part.makeCompound(art_squares), COL_ART)
    _add_part(doc, grp_asm, "Flute_Rail_Seated", fr_seated, COL_PETG)

    cc_slide = corner_cap.copy()
    cc_slide.translate(App.Vector(0.0, -7.0, 0.0))
    _add_part(doc, grp_asm, "Corner_Cap_Sliding_Y", cc_slide, COL_CORNER)
    _add_part(doc, grp_asm, "Side_Rail_Seated", sr_seated, COL_PETG)

    for idx, (py, dx) in enumerate(
        [(18.0 - 7.0, -8.0), (CORNER_LEG_LEN - LAP_LEN / 2.0, -8.0), (CORNER_LEG_LEN - LAP_LEN + 40.0, 0.0)],
        start=1,
    ):
        p = slim_tack.copy()
        p.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -90.0)
        p.translate(App.Vector(dx, py, 0.0))
        tag = "Seated" if dx == 0.0 else "PushIn"
        _add_part(doc, grp_asm, f"Slim_Side_Tack_{idx}_{tag}", p, COL_PIN)

    # Group 2: Flat Print-Plate Layout
    grp_plate = doc.addObject("App::DocumentObjectGroup", "Print_Plate_Layout")
    px0 = 175.0
    p1 = _ground_z0(flute_rail); p1.translate(App.Vector(px0, 10.0, 0.0))
    p2 = _ground_z0(side_rail); p2.translate(App.Vector(px0, 38.0, 0.0))
    p3 = _ground_z0(corner_print); p3.translate(App.Vector(px0, 58.0, 0.0))
    p4_base = _ground_z0(slim_tack)
    p5 = _ground_z0(fit_gauge); p5.translate(App.Vector(px0 + 62.0, 62.0, 0.0))

    _add_part(doc, grp_plate, "Plate_01_Flute_Rail", p1, COL_PETG)
    _add_part(doc, grp_plate, "Plate_02_Side_Rail", p2, COL_PETG)
    _add_part(doc, grp_plate, "Plate_03_Corner_Cap_FlippedFlat", p3, COL_CORNER)
    for k in range(3):
        pk = p4_base.copy()
        pk.translate(App.Vector(px0 + 92.0 + k * 8.0, 10.0, 0.0))
        _add_part(doc, grp_plate, f"Plate_04_Slim_Tack_{k+1}", pk, COL_PIN)
    _add_part(doc, grp_plate, "Plate_05_Tongue_Fit_Gauge", p5, COL_GAUGE)

    doc.recompute()

    for obj in list(grp_asm.Group) + list(grp_plate.Group):
        _export_stl(obj.Shape, mesh_dir / f"{obj.Name}.stl", deflection=0.04)

    target = GEN / "charuco-frame-r004-test-kit.FCStd"
    doc.saveAs(str(target))
    with zipfile.ZipFile(target, "r") as zf:
        assert zf.testzip() is None
        assert "Document.xml" in zf.namelist()

    App.closeDocument(doc.Name)
    reopened = App.openDocument(str(target))
    parts = [o for o in reopened.Objects if o.isDerivedFrom("Part::Feature")]
    assert all(o.Shape.isValid() for o in parts)
    App.closeDocument(reopened.Name)

    kit_cm3 = (flute_rail.Volume + side_rail.Volume + corner_cap.Volume + 3 * slim_tack.Volume + fit_gauge.Volume) / 1000.0
    report = {
        "revision": "r004-test-kit",
        "units": "mm",
        "slim_side_tack": {
            "thickness_mm": PIN_T,
            "shank_width_mm": PIN_SHANK_W,
            "barb_width_mm": PIN_BARB_W,
            "tip_width_mm": PIN_TIP_W,
            "flush_head_mm": [round(PIN_HEAD_SLOT_W - 2 * PIN_CLEAR, 2), PIN_T],
            "board_penetration_mm": PIN_PENETRATION,
            "support_free_flat_print": True,
        },
        "clearances_verified": {
            "corner_flute_rail_overlap_mm3": round(ov_corner_flute, 6),
            "corner_side_rail_overlap_mm3": round(ov_corner_side, 6),
            "tack_corner_overlap_mm3": round(ov_pin_corner, 6),
            "tack_side_rail_overlap_mm3": round(ov_pin_side, 6),
        },
        "test_kit_solid_volume_cm3": round(kit_cm3, 2),
        "est_total_mass_solid_g": round(kit_cm3 * 1.27, 1),
        "native_file": str(target.relative_to(ROOT)),
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "release_stls": sorted(p.name for p in REL.glob("*.stl")),
        "part_count": len(parts),
        "all_shapes_valid": True,
        "zip_and_reopen_verified": True,
        "physical_fit_status": "ready for physical test print",
    }
    (GEN / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("CHARUCO_FRAME_R004_OK")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(ROOT / "tools" / "cad"))
    from process_lifecycle import finish_isolated
    code = 0
    try:
        code = main()
    except Exception:
        import traceback
        traceback.print_exc()
        code = 1
    finish_isolated(code)
