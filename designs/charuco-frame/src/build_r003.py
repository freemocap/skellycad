"""Build the R003 tight-profile, kinematically clean test-print kit for the
FreeMoCap ChArUco board (4.0 mm Coroplast).

Fixes every issue identified in R002 review:
1. Tight, low-profile edge trim: 5.4 mm thick (only 0.7 mm proud per face) x
   5.5 mm wide outward, beveling right down to the 4.0 mm board edges with
   0.0 mm face overlap (zero artwork obstruction).
2. Kinematically valid single-axis corner installation:
   - Corner slides straight into the open flutes (+Y).
   - Corner Leg Y (closed side edge) has NO fixed inward spikes blocking +Y motion.
   - Side Rail drops onto the side edge (+X) over Corner Leg Y's half-lap, then
     separate push-through Locking Pins press straight through aligned slots (+X)
     to lock the corner, side rail, and board together cleanly.
   - Corner Leg X locks to the Flute Rail via a Y-sliding stepped half-lap hook
     (slides straight in along +Y and locks against X separation).
3. Stout, smoothly tapered flute tongues (replacing spindly thin spikes):
   - 2.8 mm wide x 3.2 mm thick at the root with a wide flared root transition,
     tapering smoothly in both width and thickness over 11 mm to a rounded nose.
   - Includes a 3-step Tapered Tongue Fit Gauge (2.8 / 3.1 / 3.4 mm root height)
     with 1..3 tactile pips to dial in exact flute snugness on the real board.

Outputs:
- Native FreeCAD assembly: generated/charuco-frame/r003/charuco-frame-r003-test-kit.FCStd
- Print-ready STLs (grounded Z=0, mm): releases/charuco-frame/r003-test-kit/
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
GEN = ROOT / "generated" / "charuco-frame" / "r003"
REL = ROOT / "releases" / "charuco-frame" / "r003-test-kit"

# ---------------------------------------------------------------------------
# Parametric dimensions (all in mm)
# Board/Print frame: Z in [0, TRIM_T], board centerline at Z = Z_MID
# ---------------------------------------------------------------------------
BOARD_T = 4.0
FLUTE_CAVITY_H = 3.2
FLUTE_PITCH = 4.0

# Tight low-profile trim cross-section
TRIM_T = 5.4               # 0.7 mm proud per face (tight!)
Z_MID = TRIM_T / 2.0       # 2.7 mm
TRIM_W = 5.5               # 5.5 mm wide outward from board edge (Y in [-5.5, 0])
CHAMFER_OUTER = 1.0        # crisp 45-deg outer perimeter bevel
CHAMFER_INNER = 0.7        # tapers cleanly right to the 4.0 mm board faces!

# Test piece lengths
TEST_RAIL_LEN = 80.0
CORNER_LEG_LEN = 48.0
LAP_LEN = 11.0             # stepped half-lap overlap length
LAP_CLEAR = 0.15           # mating clearance on half-lap joints

# Y-sliding half-lap X-lock lug/pocket (on Leg X <-> Flute Rail)
LUG_X0 = 3.5               # distance from lap tip
LUG_X1 = 7.5               # 4.0 mm wide locking lug
LUG_Y0 = -3.4              # pocket opens at -Y (outer edge) so corner slides straight in along +Y!
LUG_Y1 = -1.6              # stops 1.6 mm short of board edge

# Push-through Side Locking Pin (passes through Side Rail / Corner Leg Y along +X)
PIN_SLOT_W = 4.8           # along rail length (Y on side rail, X in local rail coords)
PIN_SLOT_H = 2.4           # in Z (centered at Z_MID -> Z in [1.5, 3.9], leaves 1.5 mm walls!)
PIN_HEAD_W = 6.8
PIN_HEAD_H = 4.2           # flush recessed into outer trim wall
PIN_HEAD_D = 1.6           # counterbore depth from outer edge (Y = -5.5 .. -3.9)

PIN_CLEAR = 0.15
PIN_SHANK_W = PIN_SLOT_W - 2.0 * PIN_CLEAR   # 4.5 mm
PIN_SHANK_H = PIN_SLOT_H - 2.0 * PIN_CLEAR   # 2.1 mm
PIN_PENETRATION = 7.5      # protrudes 7.5 mm past board edge into outer Coroplast flute
PIN_TOTAL_LEN = TRIM_W + PIN_PENETRATION     # 13.0 mm total from outer face to spear tip

# Stout, smoothly tapered flute tongues (lofted 3-station smooth wedge!)
TONGUE_LEN = 11.0
TONGUE_BASE_W = 3.6        # wide flared root merging smoothly into rail
TONGUE_ROOT_W = 2.8        # fills ~3.4 mm flute solidly
TONGUE_TIP_W = 1.4         # smooth rounded-taper lead-in nose
TONGUE_BASE_H = 3.4        # blends solidly into the 4.0 mm inner edge
TONGUE_ROOT_H = 3.15       # snug nominal flute fit (gauge tests 2.8 / 3.1 / 3.4)
TONGUE_TIP_H = 1.6         # effortless entry taper

GAUGE_ROOT_HEIGHTS = [2.8, 3.1, 3.4]


# ---------------------------------------------------------------------------
# Profile & solid builders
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
    """Create a smooth rounded-rectangle wire in the XZ plane at given Y."""
    hw = w / 2.0
    hh = h / 2.0
    r = min(r, hw * 0.85, hh * 0.85)
    # 8-point chamfered/rounded octagon for rock-solid OCCT multi-station lofting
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
    """Tight 5.4 x 5.5 mm beveled trim cross-section (Y in [-5.5, 0], Z in [0, 5.4])."""
    w = TRIM_W
    t = TRIM_T
    co = CHAMFER_OUTER
    ci = CHAMFER_INNER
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
    """Build one stout, smoothly tapered flute tongue (lofted multi-station wedge).

    Starts embedded at Y = -0.6 inside the rail, flares cleanly through Y = 0,
    holds full stout grip cross-section, then tapers gracefully to Y = TONGUE_LEN.
    """
    base_h = min(max(root_h + 0.35, 3.3), BOARD_T - 0.1)
    base_w = root_w + 0.9
    mid_h = root_h * 0.96
    mid_w = root_w * 0.92
    tip_h = min(TONGUE_TIP_H, root_h * 0.58)
    tip_w = min(TONGUE_TIP_W, root_w * 0.55)

    # 5 smooth cross-section stations from embedded root -> tapered bullet nose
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


def build_pin_slot_cutter(x_center: float, counterbore: bool = True) -> Part.Shape:
    """Cut a through-slot (+ optional outer flush counterbore) for a Push-Through Pin."""
    slot = Part.makeBox(
        PIN_SLOT_W,
        TRIM_W + 2.0,
        PIN_SLOT_H,
        App.Vector(x_center - PIN_SLOT_W / 2.0, -TRIM_W - 1.0, Z_MID - PIN_SLOT_H / 2.0),
    )
    if not counterbore:
        return slot
    cb = Part.makeBox(
        PIN_HEAD_W,
        PIN_HEAD_D + 1.0,
        PIN_HEAD_H,
        App.Vector(x_center - PIN_HEAD_W / 2.0, -TRIM_W - 1.0, Z_MID - PIN_HEAD_H / 2.0),
    )
    return slot.fuse(cb).removeSplitter()


def build_push_pin() -> Part.Shape:
    """Build one flush Push-Through Side Locking Pin (local coords: X=width, Y=axis, Z=thickness).

    Outer head sits flush at Y = -TRIM_W (-5.5); tapered barbed spear shank extends
    to Y = +PIN_PENETRATION (+7.5) into the outer Coroplast flute!
    """
    hw_h = (PIN_HEAD_W - 2.0 * PIN_CLEAR) / 2.0
    hh_h = (PIN_HEAD_H - 2.0 * PIN_CLEAR) / 2.0
    y_head0 = -TRIM_W + 0.05
    y_head1 = -TRIM_W + PIN_HEAD_D - PIN_CLEAR

    # Flush beveled head (chamfered slightly on outer face)
    head = Part.makeBox(
        2.0 * hw_h,
        y_head1 - y_head0,
        2.0 * hh_h,
        App.Vector(-hw_h, y_head0, Z_MID - hh_h),
    )

    # Smooth spear/wedge shank with subtle retention barbs inside the board flute
    # Planform in XY (extruded to PIN_SHANK_H in Z)
    hs = PIN_SHANK_W / 2.0       # 2.25 mm
    hb = hs + 0.35               # 2.60 mm subtle barb inside hollow flute (flexes past 0.35 mm wall)
    hn = hs - 0.35               # 1.90 mm slight neck behind barb
    ht = 0.45                    # sharp chisel point at tip
    y_tip = PIN_PENETRATION      # +7.5 mm
    y_barb = 3.2                 # 3.2 mm inside board edge (sits inside first hollow flute!)

    pts_xy = [
        (-hs, y_head1 - 0.3),
        (hs, y_head1 - 0.3),
        (hs, 0.2),
        (hn, 2.2),
        (hb, y_barb),
        (ht, y_tip),
        (-ht, y_tip),
        (-hb, y_barb),
        (-hn, 2.2),
        (-hs, 0.2),
    ]
    z0 = Z_MID - PIN_SHANK_H / 2.0
    shank = _face_xy(pts_xy, z0).extrude(App.Vector(0, 0, PIN_SHANK_H))

    # Taper the last 3.5 mm of the tip in Z too so it pierces smoothly!
    # Cut two gentle 25-deg wedge bevels off the top & bottom of the spear tip
    big = 20.0
    taper_y0 = y_barb + 0.4
    z_top = z0 + PIN_SHANK_H
    z_bot = z0
    # Upper bevel plane from (taper_y0, z_top) -> (y_tip, Z_MID + 0.35)
    up_cut = _face_yz(
        [(taper_y0, z_top), (y_tip + 1.0, z_top + 2.0), (y_tip + 1.0, Z_MID + 0.30), (y_tip, Z_MID + 0.35)],
        x=-big / 2.0,
    ).extrude(App.Vector(big, 0, 0))
    lo_cut = _face_yz(
        [(taper_y0, z_bot), (y_tip, Z_MID - 0.35), (y_tip + 1.0, Z_MID - 0.30), (y_tip + 1.0, z_bot - 2.0)],
        x=-big / 2.0,
    ).extrude(App.Vector(big, 0, 0))
    shank = shank.cut(up_cut).cut(lo_cut)

    return head.fuse(shank).removeSplitter()


def _apply_flute_rail_half_lap(body: Part.Shape, x_end: float, side: str) -> Part.Shape:
    """Cut a stepped bottom-half lap (keeps Z in [0, Z_MID]) with a -Y-open X-lock
    pocket at x_end so a mating Corner Cap slides straight in along +Y and locks in X.

    `side == 'left'` cuts at x in [0, LAP_LEN]; `side == 'right'` cuts at [x_end - LAP_LEN, x_end].
    """
    if side == "left":
        x0, x1 = -1.0, LAP_LEN
        lx0, lx1 = LUG_X0, LUG_X1
    else:
        x0, x1 = x_end - LAP_LEN, x_end + 1.0
        lx0, lx1 = x_end - LUG_X1, x_end - LUG_X0

    # Remove upper half (Z >= Z_MID) across the lap region
    top_cut = Part.makeBox(x1 - x0, TRIM_W + 4.0, TRIM_T, App.Vector(x0, -TRIM_W - 2.0, Z_MID))
    body = body.cut(top_cut)

    # Cut -Y-open locking slot into the remaining bottom half (Z in [0.9, Z_MID])
    # Opens cleanly out the outer edge (-Y) so the mating corner lug slides straight in along +Y!
    pocket = Part.makeBox(
        lx1 - lx0,
        LUG_Y1 - (-TRIM_W - 1.0),
        Z_MID - 0.9 + 0.5,
        App.Vector(lx0, -TRIM_W - 1.0, 0.9),
    )
    return body.cut(pocket).removeSplitter()


def build_flute_rail(length: float, tongue_xs: list[float]) -> Part.Shape:
    """Build tight 5.4 x 5.5 mm open-flute rail with stout tapered tongues and
    Y-sliding half-lap ends."""
    body = _face_yz(trim_profile_yz(), x=0.0).extrude(App.Vector(length, 0, 0))
    body = _apply_flute_rail_half_lap(body, 0.0, "left")
    body = _apply_flute_rail_half_lap(body, length, "right")
    for tx in tongue_xs:
        body = body.fuse(build_tapered_tongue(tx))
    return body.removeSplitter()


def build_side_rail(length: float, pin_xs: list[float]) -> Part.Shape:
    """Build tight 5.4 x 5.5 mm closed-flute side rail (ZERO fixed inward spikes!).

    Carries stepped bottom-half laps at both ends (overlapping the Corner Caps)
    and aligned push-through pin slots at both end laps plus mid-span.
    """
    body = _face_yz(trim_profile_yz(), x=0.0).extrude(App.Vector(length, 0, 0))
    # Stepped half-laps at both ends (keeps bottom half Z in [0, Z_MID], prints flat on Z=0!)
    c_left = Part.makeBox(LAP_LEN + 1.0, TRIM_W + 4.0, TRIM_T, App.Vector(-1.0, -TRIM_W - 2.0, Z_MID))
    c_right = Part.makeBox(LAP_LEN + 1.0, TRIM_W + 4.0, TRIM_T, App.Vector(length - LAP_LEN, -TRIM_W - 2.0, Z_MID))
    body = body.cut(c_left).cut(c_right)

    # Pin slots at both end-lap centers (x = LAP_LEN/2, x = length - LAP_LEN/2) + mid-span pins
    all_pins = [LAP_LEN / 2.0, length - LAP_LEN / 2.0] + list(pin_xs)
    for px in all_pins:
        # End-lap pins share the counterbore on the overlapping corner's outer face,
        # while mid-span pins counterbore directly into the side rail!
        is_lap = (px < LAP_LEN) or (px > length - LAP_LEN)
        body = body.cut(build_pin_slot_cutter(px, counterbore=True))
    return body.removeSplitter()


def build_corner_cap() -> Part.Shape:
    """Build a kinematically valid 90-deg corner cap (board corner at (0, 0), board in X>=0, Y>=0).

    Installs cleanly in ONE pure +Y motion straight into the open flutes:
    - Leg X (open-flute edge): 2 stout tapered flute tongues (+Y) + upper half-lap
      with downward locking lug that glides into the Flute Rail's -Y-open pocket!
    - Leg Y (closed-flute side edge): COMPLETELY SMOOTH inner wall (no fixed spikes!)
      + upper half-lap with aligned push-through locking pin slot!
    """
    leg_end = CORNER_LEG_LEN
    start = -TRIM_W - 2.0
    ext = leg_end - start

    leg_x = _face_yz(trim_profile_yz(), x=start).extrude(App.Vector(ext, 0, 0))
    leg_y = leg_x.copy()
    leg_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)

    # Exact 45-deg miter clip along X = Y
    big = 150.0
    keep_x = _face_xy([(-big, -big), (big, -big), (big, big)], -10.0).extrude(App.Vector(0, 0, 30.0))
    keep_y = _face_xy([(-big, -big), (big, big), (-big, big)], -10.0).extrude(App.Vector(0, 0, 30.0))
    corner = leg_x.common(keep_x).fuse(leg_y.common(keep_y)).removeSplitter()

    # Sleek 45-deg outer corner chamfer (unchamfered outer corner at (-5.5, -5.5), sum = -11.0)
    nose_sum = -8.0  # ~4.2 mm sleek corner facet, leaving ~3.9 mm solid diagonal PETG
    nose_cut = _face_xy([(-big, -big), (nose_sum + big, -big), (-big, nose_sum + big)], -10.0).extrude(
        App.Vector(0, 0, 30.0)
    )
    corner = corner.cut(nose_cut).removeSplitter()

    # Leg X end: upper half-lap (removes bottom half Z <= Z_MID + LAP_CLEAR) + locking lug!
    lap_x0 = leg_end - LAP_LEN
    bot_cut_x = Part.makeBox(
        LAP_LEN + 1.0, TRIM_W + 4.0, Z_MID + LAP_CLEAR + 1.0, App.Vector(lap_x0, -TRIM_W - 2.0, -1.0)
    )
    corner = corner.cut(bot_cut_x)

    # Add downward X-locking lug on Leg X half-lap (fits cleanly inside Flute Rail's pocket!)
    lug_x = Part.makeBox(
        (LUG_X1 - LUG_X0) - 2.0 * LAP_CLEAR,
        (LUG_Y1 - LUG_Y0) - 2.0 * LAP_CLEAR,
        (Z_MID - 0.9) - LAP_CLEAR + 0.5,
        App.Vector(
            lap_x0 + LUG_X0 + LAP_CLEAR,
            LUG_Y0 + LAP_CLEAR,
            0.9 + LAP_CLEAR,
        ),
    )
    corner = corner.fuse(lug_x)

    # Leg Y end: upper half-lap (removes bottom half Z <= Z_MID + LAP_CLEAR) + aligned pin slot!
    # In board frame, Leg Y runs along +Y with outer edge at X = -TRIM_W, board at X = 0
    lap_y0 = leg_end - LAP_LEN
    bot_cut_y = Part.makeBox(
        TRIM_W + 4.0, LAP_LEN + 1.0, Z_MID + LAP_CLEAR + 1.0, App.Vector(-TRIM_W - 2.0, lap_y0, -1.0)
    )
    corner = corner.cut(bot_cut_y)

    # Aligned push-through pin slot right through Leg Y's end lap (y = leg_end - LAP_LEN/2)
    # plus an extra pin slot closer to the corner (y = 18.0) if you want direct corner pinning!
    for py in (18.0, leg_end - LAP_LEN / 2.0):
        slot_y = build_pin_slot_cutter(py, counterbore=True)
        slot_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)
        corner = corner.cut(slot_y)

    # Add 2 stout tapered flute tongues on Leg X ONLY (pointing +Y into open flutes!)
    # Aligned to 4 mm flute centers: x = 10.0, 26.0 (well clear of end lap at 37..48)
    for tx in (10.0, 26.0):
        corner = corner.fuse(build_tapered_tongue(tx))

    return corner.removeSplitter()


def build_tongue_fit_gauge() -> Part.Shape:
    """Build a compact 3-step Tapered Tongue Fit Gauge (2.8 / 3.1 / 3.4 mm root height).

    Marked with 1, 2, 3 tactile pips on the top face so you can test exact flute fit
    on your real Coroplast board in one 5-minute print.
    """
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
    """Build a realistic 4 mm Coroplast reference coupon with hollow vertical flutes."""
    z0 = Z_MID - BOARD_T / 2.0
    skin_t = 0.4
    rib_t = 0.4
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

    COL_PETG = (0.16, 0.19, 0.23)       # sleek matte charcoal PETG
    COL_CORNER = (0.22, 0.28, 0.34)     # slightly lighter slate so corner seam is easy to see
    COL_PIN = (0.90, 0.52, 0.16)        # warm orange push-through side locking pins
    COL_GAUGE = (0.20, 0.56, 0.62)      # teal tongue fit gauge
    COL_BOARD = (0.95, 0.95, 0.93)      # white 4 mm Coroplast reference coupon
    COL_ART = (0.11, 0.11, 0.12)        # edge-to-edge ChArUco pattern (1.5 mm margin!)

    # -----------------------------------------------------------------------
    # Build canonical parts and verify geometry + zero seated clashes
    # -----------------------------------------------------------------------
    # Flute rail tongues aligned to nominal 4 mm flutes when mated to corner at X = CORNER_LEG_LEN - LAP_LEN (37.0):
    # Board flute centers are at X = 2, 6, 10, 14, ... (4k + 2).
    # With flute rail starting at X = 37.0: local x = 13.0 -> world 50.0 (4*12+2!),
    # local x = 29.0 -> world 66.0 (4*16+2!), local x = 45.0 -> world 82.0, local x = 61.0 -> world 98.0!
    flute_rail = build_flute_rail(TEST_RAIL_LEN, [17.0, 33.0, 49.0, 65.0])
    side_rail = build_side_rail(TEST_RAIL_LEN, [40.0])
    corner_cap = build_corner_cap()
    push_pin = build_push_pin()
    fit_gauge = build_tongue_fit_gauge()

    for name, sh in [
        ("flute_rail", flute_rail),
        ("side_rail", side_rail),
        ("corner_cap", corner_cap),
        ("push_pin", push_pin),
        ("fit_gauge", fit_gauge),
    ]:
        assert sh.isValid() and sh.Volume > 0, f"Invalid solid: {name}"

    # Verify seated mating clearances (zero overlap!)
    # 1) Corner Cap <-> Flute Rail seated on Leg X (overlapping X in [37, 48])
    fr_seated = flute_rail.copy()
    fr_seated.translate(App.Vector(CORNER_LEG_LEN - LAP_LEN, 0.0, 0.0))
    ov_corner_flute = corner_cap.common(fr_seated).Volume
    assert ov_corner_flute < 1e-3, f"Corner/FluteRail overlap: {ov_corner_flute}"

    # 2) Corner Cap <-> Side Rail seated on Leg Y (overlapping Y in [37, 48])
    # Rotate -90 deg around Z: (x, y, z) -> (y, -x, z), keeping Z unflipped so the
    # side rail's bottom half-lap [0, Z_MID] mates cleanly under corner Leg Y's [Z_MID+0.15, TRIM_T]!
    sr_seated = side_rail.copy()
    sr_seated.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -90.0)
    sr_seated.translate(App.Vector(0.0, CORNER_LEG_LEN - LAP_LEN + TEST_RAIL_LEN, 0.0))
    ov_corner_side = corner_cap.common(sr_seated).Volume
    assert ov_corner_side < 1e-3, f"Corner/SideRail overlap: {ov_corner_side}"

    # 3) Push-Through Locking Pin seated right through Corner Leg Y + Side Rail overlap (y = 42.5)!
    pin_at_lap = push_pin.copy()
    pin_at_lap.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -90.0)
    pin_at_lap.translate(App.Vector(0.0, CORNER_LEG_LEN - LAP_LEN / 2.0, 0.0))
    ov_pin_corner = pin_at_lap.common(corner_cap).Volume
    ov_pin_side = pin_at_lap.common(sr_seated).Volume
    assert ov_pin_corner < 1e-3, f"Pin/Corner overlap: {ov_pin_corner}"
    assert ov_pin_side < 1e-3, f"Pin/SideRail overlap: {ov_pin_side}"

    # -----------------------------------------------------------------------
    # Export print-ready STLs (grounded Z=0, mm)
    # Note: flip corner_cap upside-down (180 deg around X) for print export so
    # its upper half-laps sit flat on Z=0 (zero overhang on both lap joints!).
    # -----------------------------------------------------------------------
    corner_print = corner_cap.copy()
    corner_print.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 0, 0), 180.0)

    _export_stl(_ground_z0(flute_rail), REL / "01-flute-rail-tight-80mm.stl")
    _export_stl(_ground_z0(side_rail), REL / "02-side-rail-tight-80mm.stl")
    _export_stl(_ground_z0(corner_print), REL / "03-corner-cap-tight-48mm.stl")
    _export_stl(_ground_z0(push_pin), REL / "04-push-lock-pin.stl")
    _export_stl(_ground_z0(fit_gauge), REL / "05-tongue-fit-gauge.stl")

    # -----------------------------------------------------------------------
    # Build FreeCAD review document (Assembled Kinematics Demo + Print Plate)
    # -----------------------------------------------------------------------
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

    doc = App.newDocument("ChArUco_Frame_R003_Tight_TestKit")

    # Group 1: Assembled Corner showing exact single-axis installation kinematics
    grp_asm = doc.addObject("App::DocumentObjectGroup", "Tight_Corner_Assembly")

    board_coupon = build_corrugated_board_coupon(136.0, 136.0)
    _add_part(doc, grp_asm, "Coroplast_4mm_Fluted_Coupon", board_coupon, COL_BOARD, transparency=35)

    # Edge-to-edge ChArUco artwork (1.5 mm margin!)
    art_margin = 1.5
    sq = 33.25
    art_squares = []
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                art_squares.append(
                    Part.makeBox(sq, sq, 0.12, App.Vector(art_margin + c * sq, art_margin + r * sq, Z_MID + BOARD_T / 2.0))
                )
    _add_part(doc, grp_asm, "EdgeToEdge_ChArUco_Art_Ref", Part.makeCompound(art_squares), COL_ART)

    # Flute Rail seated cleanly on open-flute edge (Y = 0)
    _add_part(doc, grp_asm, "Flute_Rail_Seated", fr_seated, COL_PETG)

    # Corner Cap shown sliding straight in along +Y (offset -7 mm in Y so you can
    # clearly see the stout tapered tongues lining up with the flutes AND Leg X's
    # half-lap lug gliding into the Flute Rail's pocket, while Leg Y glides cleanly
    # past the closed side edge!)
    cc_slide = corner_cap.copy()
    cc_slide.translate(App.Vector(0.0, -7.0, 0.0))
    _add_part(doc, grp_asm, "Corner_Cap_Sliding_Y", cc_slide, COL_CORNER)

    # Side Rail seated cleanly on closed side edge (X = 0)
    _add_part(doc, grp_asm, "Side_Rail_Seated", sr_seated, COL_PETG)

    # Three Push-Through Side Locking Pins:
    # - Pin 1 (at corner Leg Y y=18, exploded -9 mm in X to show push-through!)
    # - Pin 2 (at Corner/SideRail overlap y=42.5, exploded -9 mm in X!)
    # - Pin 3 (mid-span of Side Rail y=77, SEATED FLUSH inside the tight trim!)
    for idx, (py, dx) in enumerate([(18.0 - 7.0, -9.0), (CORNER_LEG_LEN - LAP_LEN / 2.0, -9.0), (CORNER_LEG_LEN - LAP_LEN + 40.0, 0.0)], start=1):
        p = push_pin.copy()
        p.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), -90.0)
        p.translate(App.Vector(dx, py, 0.0))
        tag = "Seated" if dx == 0.0 else "PushIn"
        _add_part(doc, grp_asm, f"Side_Lock_Pin_{idx}_{tag}", p, COL_PIN)

    # Group 2: Flat Print-Plate Layout (all Z=0, max height 5.4 mm!)
    grp_plate = doc.addObject("App::DocumentObjectGroup", "Print_Plate_Layout")
    px0 = 175.0

    p1 = _ground_z0(flute_rail); p1.translate(App.Vector(px0, 10.0, 0.0))
    p2 = _ground_z0(side_rail); p2.translate(App.Vector(px0, 38.0, 0.0))
    p3 = _ground_z0(corner_print); p3.translate(App.Vector(px0, 58.0, 0.0))
    p4_base = _ground_z0(push_pin)
    p5 = _ground_z0(fit_gauge); p5.translate(App.Vector(px0 + 62.0, 62.0, 0.0))

    _add_part(doc, grp_plate, "Plate_01_Flute_Rail", p1, COL_PETG)
    _add_part(doc, grp_plate, "Plate_02_Side_Rail", p2, COL_PETG)
    _add_part(doc, grp_plate, "Plate_03_Corner_Cap_FlippedFlat", p3, COL_CORNER)
    for k in range(3):
        pk = p4_base.copy()
        pk.translate(App.Vector(px0 + 92.0 + k * 11.0, 10.0, 0.0))
        _add_part(doc, grp_plate, f"Plate_04_Push_Pin_{k+1}", pk, COL_PIN)
    _add_part(doc, grp_plate, "Plate_05_Tongue_Fit_Gauge", p5, COL_GAUGE)

    doc.recompute()

    # Export preview meshes
    for obj in list(grp_asm.Group) + list(grp_plate.Group):
        _export_stl(obj.Shape, mesh_dir / f"{obj.Name}.stl", deflection=0.04)

    # Save native .FCStd, verify ZIP + Document.xml + reopen
    target = GEN / "charuco-frame-r003-test-kit.FCStd"
    doc.saveAs(str(target))
    with zipfile.ZipFile(target, "r") as zf:
        assert zf.testzip() is None
        assert "Document.xml" in zf.namelist()

    App.closeDocument(doc.Name)
    reopened = App.openDocument(str(target))
    parts = [o for o in reopened.Objects if o.isDerivedFrom("Part::Feature")]
    assert all(o.Shape.isValid() for o in parts)
    App.closeDocument(reopened.Name)

    kit_cm3 = (flute_rail.Volume + side_rail.Volume + corner_cap.Volume + 3 * push_pin.Volume + fit_gauge.Volume) / 1000.0
    report = {
        "revision": "r003-test-kit",
        "units": "mm",
        "profile": {
            "trim_thickness_mm": TRIM_T,
            "proud_per_face_mm": round((TRIM_T - BOARD_T) / 2.0, 2),
            "trim_width_mm": TRIM_W,
            "face_overlap_mm": 0.0,
        },
        "tapered_flute_tongues": {
            "length_mm": TONGUE_LEN,
            "flared_base_width_mm": TONGUE_BASE_W,
            "root_width_mm": TONGUE_ROOT_W,
            "root_height_mm": TONGUE_ROOT_H,
            "tip_width_mm": TONGUE_TIP_W,
            "tip_height_mm": TONGUE_TIP_H,
            "gauge_steps_mm": GAUGE_ROOT_HEIGHTS,
        },
        "push_through_lock_pin": {
            "total_length_mm": PIN_TOTAL_LEN,
            "board_penetration_mm": PIN_PENETRATION,
            "shank_mm": [PIN_SHANK_W, PIN_SHANK_H],
            "flush_head_mm": [round(PIN_HEAD_W - 2 * PIN_CLEAR, 2), round(PIN_HEAD_H - 2 * PIN_CLEAR, 2)],
        },
        "clearances_verified": {
            "corner_flute_rail_overlap_mm3": round(ov_corner_flute, 6),
            "corner_side_rail_overlap_mm3": round(ov_corner_side, 6),
            "pin_corner_overlap_mm3": round(ov_pin_corner, 6),
            "pin_side_rail_overlap_mm3": round(ov_pin_side, 6),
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
    print("CHARUCO_FRAME_R003_OK")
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
