"""Build the R002 flush / in-flute test-print kit for the FreeMoCap ChArUco board.

R002 shifts from an overlapping 8 mm U-lip (R001) to a sleek flush perimeter trim
that preserves full visibility of ChArUco artwork right up to ~1-2 mm from the edge:
- Open-flute edges: spaced narrow tapered fingers ("nubbins") that slide into the
  hollow ~3.2 mm Coroplast flutes (PETG rigid core + co-printed TPU grip ribs).
- Closed-flute side edges: thin flat spear-blade tabs that pierce into the outer
  side flute (zero face overlap) while the closed 4-sided corner frame holds tension.
- Corner cap test piece carries a 1.2 mm micro-lip so the user can physically A/B
  compare 0.0 mm zero-lip rails vs. a 1.2 mm micro-lip on a real ChArUco board.
- Hidden internal double-ended snap-joiner pins lock rails and corners cleanly
  without glue or visible front/back hardware.
- Includes a 4-step Flute Fit Gauge (2.8 / 3.0 / 3.2 / 3.4 mm) to dial in exact
  internal flute grip on the physical board before printing a full frame.

All parts print flat on Z=0 (XY = board plane) for continuous filament strength
into every finger, blade, corner, and snap pin.

Outputs:
- Native FreeCAD review assembly: generated/charuco-frame/r002/charuco-frame-r002-test-kit.FCStd
- Print-ready STLs (grounded at Z=0, mm): releases/charuco-frame/r002-test-kit/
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
GEN = ROOT / "generated" / "charuco-frame" / "r002"
REL = ROOT / "releases" / "charuco-frame" / "r002-test-kit"

# ---------------------------------------------------------------------------
# Parametric dimensions (all in mm)
# Print/Board frame: Z in [0, TRIM_T], board centerline at Z = TRIM_T / 2
# ---------------------------------------------------------------------------
BOARD_T = 4.0
FLUTE_CAVITY_H = 3.2       # nominal hollow height inside 4 mm Coroplast (skins ~0.4 mm each)
FLUTE_PITCH = 4.0          # nominal flute pitch for visual reference board

TRIM_T = 7.6               # total thickness (1.8 mm proud of 4 mm board front & back)
Z_MID = TRIM_T / 2.0       # 3.8 mm
TRIM_W = 10.0              # radial width outward from board edge (Y in [-10, 0])
CHAMFER_OUTER = 1.4        # sleek 45-deg bevel on outer perimeter edges
CHAMFER_INNER = 0.8        # subtle bevel on inner board-facing edges

# Micro-lip comparison option (on Corner Cap)
MICRO_LIP_OVERLAP = 1.2    # stays strictly inside 1-2 mm border clearance
MICRO_LIP_SLOT = 4.10      # Z in [1.75, 5.85] -> 0.05 mm/side nominal clearance on 4.0 mm board

# Test piece lengths
TEST_RAIL_LEN = 80.0
CORNER_LEG_LEN = 50.0
SEAM_GAP = 0.2

# Hidden internal axial snap-pin joint
SOCK_DEPTH = 15.5
SOCK_Y0 = -7.6             # leaves 2.4 mm solid outer PETG wall (Y=-10..-7.6)
SOCK_Y1 = -2.4             # leaves 2.4 mm solid inner PETG wall (Y=-2.4..0)
SOCK_Z0 = 2.0              # leaves 2.0 mm solid top/bottom PETG walls
SOCK_Z1 = 5.6
WIN_X0 = 8.8               # outer-edge catch/release window
WIN_X1 = 12.6
WIN_Z0 = SOCK_Z0           # matches socket floor (2.0) -> 0.15 mm clearance under nub
WIN_Z1 = SOCK_Z1           # matches socket roof (5.6) -> 0.15 mm clearance above nub

PIN_CLEAR = 0.15
PIN_HALF_LEN = 14.8        # 29.6 mm total length
PIN_Z0 = SOCK_Z0 + PIN_CLEAR        # 2.15
PIN_Z1 = SOCK_Z1 - PIN_CLEAR        # 5.45 -> 3.30 mm thick
PIN_BACK_Y0 = -4.0
PIN_BACK_Y1 = SOCK_Y1 - PIN_CLEAR   # -2.55 -> 1.45 mm thick backbone
PIN_ARM_Y0 = SOCK_Y0 + PIN_CLEAR    # -7.45
PIN_ARM_Y1 = -6.35                  # 1.10 mm thick compliant spring arm
PIN_BRIDGE_X = 2.2                  # solid center bridge half-length
PIN_NUB_X0 = 9.0                    # sharp 90-deg retention shoulder
PIN_NUB_X1 = 10.6                   # flat crest end
PIN_NUB_X2 = 12.4                   # tapered insertion ramp end
PIN_NUB_PROTRUDE = 0.80             # snaps outward to Y = -8.25 inside outer wall window

# Flute fingers ("nubbins") for open-flute edges
FINGER_LEN = 16.0
FINGER_W = 1.8             # narrow enough to fit any ~3.2-4.0 mm Coroplast flute
FINGER_TIP_W = 0.9
FINGER_TAPER_LEN = 4.5
FINGER_PETG_H = 2.6        # rigid PETG core height (Z = 2.5 .. 5.1)
FINGER_TPU_H = 3.35        # co-printed TPU grip rib crest height (Z = 2.125 .. 5.475)

# Side spear-blade tabs for closed-flute side edges
BLADE_LEN = 8.5
BLADE_ROOT_W = 6.2
BLADE_BARB_Y = 4.2
BLADE_BARB_W = 6.8         # subtle 0.3 mm/side hook once inside outer flute
BLADE_TIP_W = 0.6
BLADE_H = 1.6              # centered at Z_MID (Z = 3.0 .. 4.6)

# Flute Fit Gauge parameters (4 pure-PETG stepped fingers)
GAUGE_HEIGHTS = [2.8, 3.0, 3.2, 3.4]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def _face_yz(pts_yz: list[tuple[float, float]], x: float = 0.0) -> Part.Face:
    vecs = [App.Vector(x, y, z) for y, z in pts_yz]
    vecs.append(vecs[0])
    return Part.Face(Part.makePolygon(vecs))


def _face_xy(pts_xy: list[tuple[float, float]], z: float = 0.0) -> Part.Face:
    vecs = [App.Vector(x, y, z) for x, y in pts_xy]
    vecs.append(vecs[0])
    return Part.Face(Part.makePolygon(vecs))


def trim_profile_yz(micro_lip: bool = False) -> list[tuple[float, float]]:
    """Return CCW (y, z) polygon for the sleek flush perimeter trim bar.

    Outer edge at Y = -TRIM_W (-10.0), board abutment at Y = 0.0, Z in [0, TRIM_T].
    """
    w = TRIM_W
    t = TRIM_T
    co = CHAMFER_OUTER
    ci = CHAMFER_INNER
    if not micro_lip:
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

    # Micro-lip extends +1.2 mm onto board top & bottom faces with 45-deg lead-in
    # so the upper lip (only 1.2 mm overhang) prints cleanly without supports.
    lip = MICRO_LIP_OVERLAP
    z_lo = Z_MID - MICRO_LIP_SLOT / 2.0  # 1.75
    z_hi = Z_MID + MICRO_LIP_SLOT / 2.0  # 5.85
    # 45-deg underside slope on upper lip from (0, z_hi) -> (lip, z_hi + 0.6) -> (lip, t - 0.5)
    return [
        (-w + co, 0.0),
        (lip - 0.5, 0.0),
        (lip, 0.5),
        (lip, z_lo - 0.4),
        (lip - 0.4, z_lo),
        (0.0, z_lo),
        (0.0, z_hi),
        (lip - 0.4, z_hi),
        (lip, z_hi + 0.4),
        (lip, t - 0.5),
        (lip - 0.5, t),
        (-w + co, t),
        (-w, t - co),
        (-w, co),
    ]


def build_socket_cutter(x_at_end: float, direction: int) -> Part.Shape:
    """Cut the blind axial snap-pin socket + outer-edge catch window at one bar end."""
    # Overshoot -1.0 mm past end face for crisp boolean
    sock = Part.makeBox(
        SOCK_DEPTH + 1.0,
        SOCK_Y1 - SOCK_Y0,
        SOCK_Z1 - SOCK_Z0,
        App.Vector(-1.0, SOCK_Y0, SOCK_Z0),
    )
    win = Part.makeBox(
        WIN_X1 - WIN_X0,
        SOCK_Y0 - (-TRIM_W - 1.0) + 0.5,
        WIN_Z1 - WIN_Z0,
        App.Vector(WIN_X0, -TRIM_W - 1.0, WIN_Z0),
    )
    cutter = sock.fuse(win).removeSplitter()
    if direction == -1:
        # Mirror cleanly across X=0 by rotating 180 around Y? No, profile is symmetric in Z!
        # Rotate 180 around Y maps (x, y, z) -> (-x, y, -z); shift Z by +TRIM_T to keep Z symmetric!
        cutter.rotate(App.Vector(0, 0, Z_MID), App.Vector(0, 1, 0), 180.0)
    cutter.translate(App.Vector(x_at_end, 0.0, 0.0))
    return cutter


def build_flute_finger(x_center: float) -> tuple[Part.Shape, Part.Shape]:
    """Build one tapered flute finger (PETG core + co-printed TPU grip ribs).

    Extends from Y = -0.5 (embedded cleanly into rail body) to Y = +FINGER_LEN.
    """
    hw = FINGER_W / 2.0
    htw = FINGER_TIP_W / 2.0
    y_taper = FINGER_LEN - FINGER_TAPER_LEN
    root_fillet = 1.0  # wider root flare for strong bending transition into rail

    # XY planform of rigid PETG finger core
    pts_xy = [
        (x_center - hw - root_fillet, -0.5),
        (x_center + hw + root_fillet, -0.5),
        (x_center + hw + root_fillet, 0.0),
        (x_center + hw, 1.4),
        (x_center + hw, y_taper),
        (x_center + htw, FINGER_LEN),
        (x_center - htw, FINGER_LEN),
        (x_center - hw, y_taper),
        (x_center - hw, 1.4),
        (x_center - hw - root_fillet, 0.0),
    ]
    z0 = Z_MID - FINGER_PETG_H / 2.0
    petg_core = _face_xy(pts_xy, z0).extrude(App.Vector(0, 0, FINGER_PETG_H))

    # Co-printed TPU grip ribs: two gentle cushion pads on top & bottom faces of the
    # PETG core (at Y=3.5..6.8 and Y=8.5..11.8) rising to total height FINGER_TPU_H
    # so they compress gently against the ~3.2 mm Coroplast skins without peeling.
    tpu_h_pad = (FINGER_TPU_H - FINGER_PETG_H) / 2.0  # 0.375 mm per face
    tpu_pads = []
    for y_start, y_end in ((3.2, 6.6), (8.2, 11.4)):
        # Trapezoidal ramped rib along Y (easy slide-in, higher friction pull-out!)
        w_pad = FINGER_W - 0.2
        # Top pad sits on z = z0 + FINGER_PETG_H, bottom pad sits below z = z0
        for sign in (+1, -1):
            z_base = (z0 + FINGER_PETG_H) if sign > 0 else z0
            z_crest = z_base + sign * tpu_h_pad
            # Build as 2D YZ trapezoid extruded in X
            yz_pts = [
                (y_start, z_base),
                (y_end, z_base),
                (y_end - 0.8, z_crest),
                (y_start + 0.5, z_crest),
            ]
            if sign < 0:
                yz_pts = list(reversed(yz_pts))
            pad = _face_yz(yz_pts, x_center - w_pad / 2.0).extrude(App.Vector(w_pad, 0, 0))
            tpu_pads.append(pad)

    # Also add a thin TPU friction collar connecting the top & bottom ribs on the
    # PETG flanks? Keep separate clean pads fused into a compound (single TPU body per rail!)
    tpu_shape = tpu_pads[0]
    for p in tpu_pads[1:]:
        tpu_shape = tpu_shape.fuse(p)

    return petg_core, tpu_shape


def build_side_blade(x_center: float) -> Part.Shape:
    """Build one thin flat barbed spear-blade tab for closed-flute side edges."""
    hr = BLADE_ROOT_W / 2.0
    hb = BLADE_BARB_W / 2.0
    ht = BLADE_TIP_W / 2.0
    neck_w = (BLADE_ROOT_W - 0.8) / 2.0

    # Planform: slight neck pinch -> subtle barb flare -> sharp chisel spear point
    pts_xy = [
        (x_center - hr, -0.5),
        (x_center + hr, -0.5),
        (x_center + hr, 0.0),
        (x_center + neck_w, 3.6),
        (x_center + hb, BLADE_BARB_Y),
        (x_center + ht, BLADE_LEN),
        (x_center - ht, BLADE_LEN),
        (x_center - hb, BLADE_BARB_Y),
        (x_center - neck_w, 3.6),
        (x_center - hr, 0.0),
    ]
    z0 = Z_MID - BLADE_H / 2.0
    return _face_xy(pts_xy, z0).extrude(App.Vector(0, 0, BLADE_H))


def build_snap_pin() -> Part.Shape:
    """Build one symmetric hidden double-ended axial snap-joiner pin.

    Centered at X=0 seam, Y in [-8.25, -2.55], Z in [PIN_Z0, PIN_Z1].
    """
    hl = PIN_HALF_LEN
    by0, by1 = PIN_BACK_Y0, PIN_BACK_Y1
    ay0, ay1 = PIN_ARM_Y0, PIN_ARM_Y1
    bx = PIN_BRIDGE_X
    nx0, nx1, nx2 = PIN_NUB_X0, PIN_NUB_X1, PIN_NUB_X2
    ny = ay0 - PIN_NUB_PROTRUDE  # -8.25

    # Continuous solid backbone along Y in [by0, by1]
    # Center bridge connects backbone to spring arms across |x| <= bx
    # Left & right spring arms cantilever from |x|=bx out to |x|=hl with ramped click-nubs
    # Trace outer perimeter cleanly CCW in XY:
    pts_xy = [
        # Top inner edge (back of spine, Y = by1)
        (-hl, by1),
        (hl, by1),
        # Right spine tip
        (hl, by0),
        (bx, by0),
        # Inner wall of right flex gap -> right arm inner face
        (bx, ay1),
        (hl, ay1),
        # Right arm tip + chamfered entry + click-nub
        (hl, ay0 + 0.3),
        (hl - 0.4, ay0),
        (nx2, ay0),
        (nx1, ny),
        (nx0, ny),
        (nx0, ay0),
        # Across center outer face (continuous across |x| <= nx0)
        (-nx0, ay0),
        (-nx0, ny),
        (-nx1, ny),
        (-nx2, ay0),
        (-hl + 0.4, ay0),
        (-hl, ay0 + 0.3),
        # Left arm inner face -> left flex gap -> left spine tip
        (-hl, ay1),
        (-bx, ay1),
        (-bx, by0),
        (-hl, by0),
    ]
    # Note: the polygon above goes CCW? Let's verify signed area & reverse if needed
    area2 = sum(
        pts_xy[i][0] * pts_xy[(i + 1) % len(pts_xy)][1]
        - pts_xy[(i + 1) % len(pts_xy)][0] * pts_xy[i][1]
        for i in range(len(pts_xy))
    )
    if area2 < 0:
        pts_xy = list(reversed(pts_xy))

    pin = _face_xy(pts_xy, PIN_Z0).extrude(App.Vector(0, 0, PIN_Z1 - PIN_Z0))

    # Add tiny 0.4 mm fillet/relief cylinders at the flex-gap inner roots (x=+-bx)
    # Wait: cutting a small r=0.5 mm cylinder centered at (+-bx, (by0+ay1)/2) relieves stress!
    # Check gap width: ay1 = -6.35, by0 = -4.0 -> gap height = 2.35 mm -> r = 1.175 mm!
    r_rel = (by0 - ay1) / 2.0
    y_mid = (by0 + ay1) / 2.0
    for sign in (+1, -1):
        cyl = Part.makeCylinder(r_rel, PIN_Z1 - PIN_Z0 + 2.0, App.Vector(sign * bx, y_mid, PIN_Z0 - 1.0))
        pin = pin.cut(cyl)

    return pin.removeSplitter()


def build_flute_rail(length: float, finger_xs: list[float], micro_lip: bool = False) -> tuple[Part.Shape, Part.Shape]:
    """Build an open-flute test rail (PETG shell+finger cores, TPU grip ribs)."""
    body = _face_yz(trim_profile_yz(micro_lip=micro_lip), x=0.0).extrude(App.Vector(length, 0, 0))
    body = body.cut(build_socket_cutter(0.0, +1)).cut(build_socket_cutter(length, -1))

    tpu_list = []
    for fx in finger_xs:
        f_petg, f_tpu = build_flute_finger(fx)
        body = body.fuse(f_petg)
        tpu_list.append(f_tpu)

    body = body.removeSplitter()
    tpu_all = Part.makeCompound(tpu_list) if len(tpu_list) > 1 else tpu_list[0]
    return body, tpu_all


def build_side_blade_rail(length: float, blade_xs: list[float], micro_lip: bool = False) -> Part.Shape:
    """Build a closed-flute side test rail with thin flat spear-blade tabs."""
    body = _face_yz(trim_profile_yz(micro_lip=micro_lip), x=0.0).extrude(App.Vector(length, 0, 0))
    body = body.cut(build_socket_cutter(0.0, +1)).cut(build_socket_cutter(length, -1))
    for bx in blade_xs:
        body = body.fuse(build_side_blade(bx))
    return body.removeSplitter()


def build_corner_cap(micro_lip: bool = True) -> tuple[Part.Shape, Part.Shape]:
    """Build a 90-deg corner cap (board corner at (0, 0), board in X>=0, Y>=0).

    Leg X (open-flute edge) gets 2 flute fingers; Leg Y (closed-flute edge) gets
    1 spear-blade tab. Both free ends carry hidden snap-pin sockets.
    """
    leg_end = CORNER_LEG_LEN - SEAM_GAP / 2.0
    start = -TRIM_W - 2.0
    ext = leg_end - start

    # Build raw X-leg and mirror/rotate into Y-leg (note: Z is symmetric around Z_MID!)
    leg_x = _face_yz(trim_profile_yz(micro_lip=micro_lip), x=start).extrude(App.Vector(ext, 0, 0))
    leg_y = leg_x.copy()
    leg_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)

    # Exact 45-deg miter clip along X = Y
    big = 150.0
    keep_x = _face_xy([(-big, -big), (big, -big), (big, big)], -10.0).extrude(App.Vector(0, 0, 30.0))
    keep_y = _face_xy([(-big, -big), (big, big), (-big, big)], -10.0).extrude(App.Vector(0, 0, 30.0))
    corner = leg_x.common(keep_x).fuse(leg_y.common(keep_y)).removeSplitter()

    # Sleek 45-deg outer corner chamfer (keeps x + y >= -14.0 -> ~8.5 mm flat corner facet)
    nose_sum = -14.0
    nose_cut = _face_xy([(-big, -big), (nose_sum + big, -big), (-big, nose_sum + big)], -10.0).extrude(
        App.Vector(0, 0, 30.0)
    )
    corner = corner.cut(nose_cut).removeSplitter()

    # Cut hidden snap-pin sockets at both free ends
    sock_x = build_socket_cutter(leg_end, -1)
    sock_y = sock_x.copy()
    sock_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)
    corner = corner.cut(sock_x).cut(sock_y)

    # Add 2 flute fingers on Leg X (x = 12, 26 mm — clear of socket at 34.4..49.9)
    tpu_parts = []
    for fx in (12.0, 26.0):
        fp, ft = build_flute_finger(fx)
        corner = corner.fuse(fp)
        tpu_parts.append(ft)

    # Add 1 spear-blade tab on Leg Y (y = 20 mm — clear of corner & socket)
    blade_y = build_side_blade(20.0)
    blade_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)
    corner = corner.fuse(blade_y)

    corner = corner.removeSplitter()
    tpu_all = Part.makeCompound(tpu_parts)
    return corner, tpu_all


def build_flute_fit_gauge() -> Part.Shape:
    """Build a compact 4-finger stepped Flute Fit Gauge (2.8, 3.0, 3.2, 3.4 mm).

    Includes 1..4 raised tactile pips on top face above each finger so you can
    immediately identify the best-fitting flute thickness on your real Coroplast.
    """
    pitch = 15.0
    length = 64.0
    body = _face_yz(trim_profile_yz(micro_lip=False), x=0.0).extrude(App.Vector(length, 0, 0))

    for idx, fh in enumerate(GAUGE_HEIGHTS):
        xc = 9.5 + idx * pitch
        hw = FINGER_W / 2.0
        htw = FINGER_TIP_W / 2.0
        y_taper = FINGER_LEN - FINGER_TAPER_LEN
        pts_xy = [
            (xc - hw - 0.8, -0.5),
            (xc + hw + 0.8, -0.5),
            (xc + hw + 0.8, 0.0),
            (xc + hw, 1.4),
            (xc + hw, y_taper),
            (xc + htw, FINGER_LEN),
            (xc - htw, FINGER_LEN),
            (xc - hw, y_taper),
            (xc - hw, 1.4),
            (xc - hw - 0.8, 0.0),
        ]
        z0 = Z_MID - fh / 2.0
        finger = _face_xy(pts_xy, z0).extrude(App.Vector(0, 0, fh))
        body = body.fuse(finger)

        # Tactile index pips (1..4 small cylinders on top face Z=TRIM_T)
        n_pips = idx + 1
        pip_r = 0.75
        pip_h = 0.6
        for p in range(n_pips):
            px = xc + (p - (n_pips - 1) / 2.0) * 2.3
            pip = Part.makeCylinder(pip_r, pip_h, App.Vector(px, -5.0, TRIM_T - 0.1))
            body = body.fuse(pip)

    return body.removeSplitter()


def build_corrugated_board_coupon(width: float = 140.0, height: float = 140.0) -> Part.Shape:
    """Build a realistic 4 mm Coroplast reference coupon WITH hollow vertical flutes!

    Board sits in X in [0, width], Y in [0, height], Z in [Z_MID - 2, Z_MID + 2].
    Open flutes face Y = 0 and Y = height; closed walls face X = 0 and X = width.
    """
    z0 = Z_MID - BOARD_T / 2.0
    skin_t = 0.4
    rib_t = 0.4
    outer = Part.makeBox(width, height, BOARD_T, App.Vector(0.0, 0.0, z0))

    # Cut hollow rectangular flutes running along Y (open at Y=0 and Y=height)
    flutes = []
    cav_w = FLUTE_PITCH - rib_t
    x = rib_t
    while x + cav_w <= width - rib_t + 1e-6:
        flutes.append(
            Part.makeBox(cav_w, height + 2.0, FLUTE_CAVITY_H, App.Vector(x, -1.0, z0 + skin_t))
        )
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

    # Colors
    COL_PETG = (0.16, 0.19, 0.23)       # matte charcoal PETG
    COL_TPU = (0.12, 0.62, 0.68)        # FreeMoCap teal 95A TPU grip ribs
    COL_PIN = (0.90, 0.52, 0.16)        # warm orange PETG hidden snap-joiner pin
    COL_GAUGE = (0.30, 0.45, 0.60)      # steel-blue flute fit gauge
    COL_BOARD = (0.95, 0.95, 0.93)      # white 4 mm Coroplast reference coupon
    COL_ART = (0.12, 0.12, 0.13)        # edge-to-edge ChArUco art zone (2 mm margin!)

    # -----------------------------------------------------------------------
    # Build canonical parts and verify geometry + zero clashes
    # -----------------------------------------------------------------------
    # Note: finger positions aligned to multiples of 4 mm + 2 mm so they sit
    # cleanly inside the nominal 4 mm flutes of the reference coupon!
    flute_rail_petg, flute_rail_tpu = build_flute_rail(TEST_RAIL_LEN, [22.0, 42.0, 62.0], micro_lip=False)
    side_rail_petg = build_side_blade_rail(TEST_RAIL_LEN, [22.0, 42.0, 62.0], micro_lip=False)
    corner_petg, corner_tpu = build_corner_cap(micro_lip=True)
    snap_pin = build_snap_pin()
    fit_gauge = build_flute_fit_gauge()

    for name, sh in [
        ("flute_rail_petg", flute_rail_petg),
        ("flute_rail_tpu", flute_rail_tpu),
        ("side_rail_petg", side_rail_petg),
        ("corner_petg", corner_petg),
        ("corner_tpu", corner_tpu),
        ("snap_pin", snap_pin),
        ("fit_gauge", fit_gauge),
    ]:
        assert sh.isValid() and sh.Volume > 0, f"Invalid solid: {name}"

    # Verify PETG/TPU zero volume overlap
    ov_rail_tpu = flute_rail_petg.common(flute_rail_tpu).Volume
    ov_corner_tpu = corner_petg.common(corner_tpu).Volume
    assert ov_rail_tpu < 1e-3, f"PETG/TPU rail overlap: {ov_rail_tpu}"
    assert ov_corner_tpu < 1e-3, f"PETG/TPU corner overlap: {ov_corner_tpu}"

    # Verify seated snap pin has zero clash with corner + mating rail
    pin_at_x = snap_pin.copy()
    pin_at_x.translate(App.Vector(CORNER_LEG_LEN, 0.0, 0.0))
    rail_at_x = flute_rail_petg.copy()
    rail_at_x.translate(App.Vector(CORNER_LEG_LEN + SEAM_GAP / 2.0, 0.0, 0.0))
    ov_pin_corner = pin_at_x.common(corner_petg).Volume
    ov_pin_rail = pin_at_x.common(rail_at_x).Volume
    assert ov_pin_corner < 1e-3, f"Pin/corner overlap: {ov_pin_corner}"
    assert ov_pin_rail < 1e-3, f"Pin/rail overlap: {ov_pin_rail}"

    # -----------------------------------------------------------------------
    # Export print-ready STLs (grounded at Z=0, mm) for Snapmaker U1
    # Multi-material parts (flute rail, corner) share exact XY/Z origin so
    # dropping both PETG + TPU STLs into OrcaSlicer as one object aligns them!
    # -----------------------------------------------------------------------
    def export_pair(petg: Part.Shape, tpu: Part.Shape, stem: str):
        bb = petg.BoundBox
        shift = App.Vector(-bb.XMin, -bb.YMin, -bb.ZMin)
        p_g = petg.copy(); p_g.translate(shift)
        t_g = tpu.copy(); t_g.translate(shift)
        _export_stl(p_g, REL / f"{stem}-petg.stl")
        _export_stl(t_g, REL / f"{stem}-tpu.stl")
        # Also export a single-material combined PETG STL for quick single-head test!
        _export_stl(p_g.fuse(t_g).removeSplitter(), REL / f"{stem}-single-material.stl")

    export_pair(flute_rail_petg, flute_rail_tpu, "01-flute-rail-zerolip-80mm")
    _export_stl(_ground_z0(side_rail_petg), REL / "02-side-rail-blades-zerolip-80mm.stl")
    export_pair(corner_petg, corner_tpu, "03-corner-cap-microlip-50mm")
    _export_stl(_ground_z0(snap_pin), REL / "04-snap-joiner-pin.stl")
    _export_stl(_ground_z0(fit_gauge), REL / "05-flute-fit-gauge.stl")

    # -----------------------------------------------------------------------
    # Build FreeCAD review document (Assembled Demo + Print Plate Layout)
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

    doc = App.newDocument("ChArUco_Frame_R002_TestKit")

    # Group 1: Assembled on 140x140 mm Corrugated Board Coupon (with real hollow flutes!)
    grp_asm = doc.addObject("App::DocumentObjectGroup", "Board_Corner_Assembly")

    board_coupon = build_corrugated_board_coupon(140.0, 140.0)
    _add_part(doc, grp_asm, "Coroplast_4mm_Fluted_Coupon", board_coupon, COL_BOARD, transparency=35)

    # Show edge-to-edge ChArUco artwork zone (only 2 mm margin from board edge!)
    art_margin = 2.0
    sq = 34.0
    art_squares = []
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                art_squares.append(
                    Part.makeBox(sq, sq, 0.12, App.Vector(art_margin + c * sq, art_margin + r * sq, Z_MID + BOARD_T / 2.0))
                )
    _add_part(doc, grp_asm, "EdgeToEdge_ChArUco_Art_Ref", Part.makeCompound(art_squares), COL_ART)

    # Corner Cap (1.2 mm micro-lip) seated right on board corner (0, 0)
    _add_part(doc, grp_asm, "Corner_MicroLip_PETG", corner_petg, COL_PETG)
    _add_part(doc, grp_asm, "Corner_MicroLip_TPU", corner_tpu, COL_TPU)

    # Open-flute Zero-Lip rail on bottom edge (pulled out -10 mm in Y so you can
    # clearly see the flute fingers sliding into the hollow Coroplast channels!)
    fr_p = flute_rail_petg.copy(); fr_p.translate(App.Vector(CORNER_LEG_LEN + SEAM_GAP / 2.0, -10.0, 0.0))
    fr_t = flute_rail_tpu.copy(); fr_t.translate(App.Vector(CORNER_LEG_LEN + SEAM_GAP / 2.0, -10.0, 0.0))
    _add_part(doc, grp_asm, "Flute_Rail_ZeroLip_PETG", fr_p, COL_PETG)
    _add_part(doc, grp_asm, "Flute_Rail_ZeroLip_TPU", fr_t, COL_TPU)

    # Hidden snap pin exploded slightly between Corner X-end and Flute Rail
    pin_x = snap_pin.copy(); pin_x.translate(App.Vector(CORNER_LEG_LEN, -10.0, 0.0))
    _add_part(doc, grp_asm, "Snap_Pin_X_Joint", pin_x, COL_PIN)

    # Closed-flute Side Blade Rail seated cleanly on left edge (X = 0) with seated snap pin!
    sr_y = side_rail_petg.copy()
    sr_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)
    sr_y.translate(App.Vector(0.0, CORNER_LEG_LEN + SEAM_GAP / 2.0, 0.0))
    _add_part(doc, grp_asm, "Side_Rail_Blades_ZeroLip_PETG", sr_y, COL_PETG)

    pin_y = snap_pin.copy()
    pin_y.rotate(App.Vector(0, 0, Z_MID), App.Vector(1, 1, 0), 180.0)
    pin_y.translate(App.Vector(0.0, CORNER_LEG_LEN, 0.0))
    _add_part(doc, grp_asm, "Snap_Pin_Y_Seated", pin_y, COL_PIN)

    # Group 2: Flat Print-Plate Test Kit Layout (placed neatly to the right, Z=0!)
    grp_plate = doc.addObject("App::DocumentObjectGroup", "Print_Plate_Test_Kit")
    px0 = 185.0

    # 1) Flute rail
    p1 = flute_rail_petg.copy(); p1.translate(App.Vector(px0, 20.0, 0.0))
    t1 = flute_rail_tpu.copy(); t1.translate(App.Vector(px0, 20.0, 0.0))
    _add_part(doc, grp_plate, "Plate_01_Flute_Rail_PETG", p1, COL_PETG)
    _add_part(doc, grp_plate, "Plate_01_Flute_Rail_TPU", t1, COL_TPU)

    # 2) Side blade rail
    p2 = side_rail_petg.copy(); p2.translate(App.Vector(px0, 62.0, 0.0))
    _add_part(doc, grp_plate, "Plate_02_Side_Blade_Rail", p2, COL_PETG)

    # 3) Corner cap
    p3 = corner_petg.copy(); p3.translate(App.Vector(px0 + 10.0, 96.0, 0.0))
    t3 = corner_tpu.copy(); t3.translate(App.Vector(px0 + 10.0, 96.0, 0.0))
    _add_part(doc, grp_plate, "Plate_03_Corner_Cap_PETG", p3, COL_PETG)
    _add_part(doc, grp_plate, "Plate_03_Corner_Cap_TPU", t3, COL_TPU)

    # 4) Two Snap Joiner Pins (grounded Z=0)
    pin_g = _ground_z0(snap_pin)
    p4a = pin_g.copy(); p4a.translate(App.Vector(px0 + 95.0, 14.0, 0.0))
    p4b = pin_g.copy(); p4b.translate(App.Vector(px0 + 95.0, 28.0, 0.0))
    _add_part(doc, grp_plate, "Plate_04_Snap_Pin_A", p4a, COL_PIN)
    _add_part(doc, grp_plate, "Plate_04_Snap_Pin_B", p4b, COL_PIN)

    # 5) 4-step Flute Fit Gauge
    p5 = fit_gauge.copy(); p5.translate(App.Vector(px0 + 95.0, 56.0, 0.0))
    _add_part(doc, grp_plate, "Plate_05_Flute_Fit_Gauge", p5, COL_GAUGE)

    doc.recompute()

    # Export preview meshes for crisp annotated rendering
    for obj in list(grp_asm.Group) + list(grp_plate.Group):
        _export_stl(obj.Shape, mesh_dir / f"{obj.Name}.stl", deflection=0.05)

    # Save native .FCStd, verify ZIP + Document.xml + reopen
    target = GEN / "charuco-frame-r002-test-kit.FCStd"
    doc.saveAs(str(target))
    with zipfile.ZipFile(target, "r") as zf:
        assert zf.testzip() is None
        assert "Document.xml" in zf.namelist()

    App.closeDocument(doc.Name)
    reopened = App.openDocument(str(target))
    parts = [o for o in reopened.Objects if o.isDerivedFrom("Part::Feature")]
    assert all(o.Shape.isValid() for o in parts)
    App.closeDocument(reopened.Name)

    # Report summary
    kit_petg_cm3 = (
        flute_rail_petg.Volume + side_rail_petg.Volume + corner_petg.Volume + 2 * snap_pin.Volume + fit_gauge.Volume
    ) / 1000.0
    kit_tpu_cm3 = (flute_rail_tpu.Volume + corner_tpu.Volume) / 1000.0

    report = {
        "revision": "r002-test-kit",
        "units": "mm",
        "concept": "Flush/in-flute attachment for edge-to-edge ChArUco artwork (<= 2 mm border)",
        "profile": {
            "trim_thickness_mm": TRIM_T,
            "trim_width_mm": TRIM_W,
            "zero_lip_overlap_mm": 0.0,
            "micro_lip_overlap_mm": MICRO_LIP_OVERLAP,
        },
        "flute_fingers": {
            "length_mm": FINGER_LEN,
            "width_mm": FINGER_W,
            "petg_core_height_mm": FINGER_PETG_H,
            "tpu_grip_crest_mm": FINGER_TPU_H,
            "gauge_steps_mm": GAUGE_HEIGHTS,
        },
        "side_blades": {
            "length_mm": BLADE_LEN,
            "thickness_mm": BLADE_H,
            "root_width_mm": BLADE_ROOT_W,
            "barb_width_mm": BLADE_BARB_W,
        },
        "clearances_verified": {
            "rail_petg_tpu_overlap_mm3": round(ov_rail_tpu, 6),
            "corner_petg_tpu_overlap_mm3": round(ov_corner_tpu, 6),
            "pin_corner_overlap_mm3": round(ov_pin_corner, 6),
            "pin_rail_overlap_mm3": round(ov_pin_rail, 6),
        },
        "test_kit_solid_volume_cm3": {
            "petg_cm3": round(kit_petg_cm3, 2),
            "tpu_cm3": round(kit_tpu_cm3, 2),
            "est_total_mass_solid_g": round(kit_petg_cm3 * 1.27 + kit_tpu_cm3 * 1.21, 1),
        },
        "native_file": str(target.relative_to(ROOT)),
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "release_stls": sorted(p.name for p in REL.glob("*.stl")),
        "part_count": len(parts),
        "all_shapes_valid": True,
        "zip_and_reopen_verified": True,
        "physical_fit_status": "ready for first physical test print",
    }
    (GEN / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("CHARUCO_FRAME_R002_OK")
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
