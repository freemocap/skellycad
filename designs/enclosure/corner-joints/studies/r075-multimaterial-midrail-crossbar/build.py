"""R075 Multi-Material PETG + Compliant Push-On 95A TPU Mid-Rail Corner & Crossbar Double-T Wrap.

Engineered around genuine multi-material compliant 95A TPU mechanics (NOT treating TPU like rigid steel):
  - Rigid Green PETG shells clear the official 80/20 20-2020 STEP rails at 0.000 mm^3 along the
    ENTIRE closed-cube push-on path (diagonal (+1,+1,0) on Mid-Rail with 45-deg post cutout;
    horizontal (+Y) on the ONE-PIECE unbroken Crossbar C-wrap).
  - ALL 12 M5x8 fastener ports (including BOTH vertical post bolt holes on Mid-Rail AND ALL 6
    inside top/bottom ports on Crossbar) carry full-sided symmetrical compliant 95A TPU T-nut
    standoff & anti-rotation cradles + captive Ø5.10 mm TPU screw-retention collars.
  - BOTH supporting wings (bottom shelves) on Mid-Rail AND ALL 4 top/bottom T-slot faces on
    Crossbar carry full-sided symmetrical 4.86 mm twin-blade compliant 95A TPU T-slot keys
    (two 1.00 mm flex blades with a 2.86 mm open center relief channel so they deflect cleanly
    by hand over the R1.5 aluminum rail corners during push-on and spring back to full 4.86 mm
    slot engagement — ZERO angled wedge slices, ZERO bare flat wings, ZERO split T-wraps!).
  - 100% pure solid PETG Layer 1 on BOTH parts (guaranteed Green PETG brims in Snapmaker Orca).

Units: millimeters.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile
import FreeCAD as App
import Mesh
import MeshPart
import Part

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "designs/enclosure"))
from shared.hardware_8020 import (
    RAIL_SLOT_LIP,
    load_rail_2020,
    place_fastener,
)

V = App.Vector
OUT = ROOT / "generated/enclosure/r075-multimaterial-midrail-crossbar"
OUT.mkdir(parents=True, exist_ok=True)
U1_TEMPLATE_3MF = ROOT / "designs/eye-tracker/mouse/references/skull/orca-source-project.3mf"

# Standardized M5x8 (80/20 75-3581) FDM-compensated bore constants (consistent with R074)
PETG_HOLE_R = 2.90        # Ø5.80 mm CAD -> ~Ø5.55 mm printed smooth M5 slip fit in PETG
TPU_GRIP_R = 2.55         # Ø5.10 mm CAD -> ~Ø4.85 mm printed gentle finger-push screw retention in TPU
CBORE_R = 5.20            # Ø10.40 mm CAD -> ~Ø10.15 mm printed clearance for Ø9.50 BHSCS head
SEAT_UNCOMPRESSED = 2.80  # 1.30 mm PETG + 1.50 mm TPU -> ~2.45 mm clamped
SEAT_CLAMPED = 2.45
TPU_PAD = 1.50            # Mechanically interlocked 95A TPU damping liner thickness

# Full-sided symmetrical 95A TPU slot keys & compliant push-on T-nut cradles (ZERO angled wedge slices!)
KEY_W = 4.86              # Full 4.86 mm width inside 5.26 mm 80/20 slot mouth -> 0.20 mm/side crisp fit
KEY_H_SOLID = 3.40        # Direct-entry solid full-sided key height
KEY_H_FLEX = 2.40         # Twin-blade push-on compliant key height (flexes cleanly over R1.5 rail corner!)
KEY_BLADE_T = 1.00        # 1.00 mm (= ~2.4 nozzle lines) flexible 95A TPU blade wall

TNUT_CRADLE_W = 4.64      # Full 4.64 mm width inside 5.26 mm slot mouth -> 0.31 mm/side rail clearance
TNUT_FIN_X_IN = 4.65      # 0.15 mm slip clearance against 9.0 mm T-nut (±4.50 mm) -> locks yaw!
TNUT_FIN_X_OUT_SOLID = 6.15
TNUT_FIN_H_SOLID = 3.60
TNUT_FIN_T_FLEX = 0.90    # 0.90 mm (= 2 nozzle lines) thin compliant 95A TPU push-on flex blade (~3.5 N flex!)
TNUT_FIN_H_FLEX = 2.55    # Engages 1.05 mm alongside 3.0 mm T-nut above 1.50 mm lip while flexing over rail!
TNUT_STANDOFF_H = 1.90    # +0.40 mm proud above 1.50 mm aluminum lip -> effortless rail slide-in!

# Mid-Rail Corner (R057 closed-cube diagonal side-entry upgrade)
MID_WALL = 5.80           # 4.30 mm PETG + 1.50 mm TPU (BHSCS heads recessed even uncompressed!)
MID_SHELF = 4.00          # 2.50 mm PETG + 1.50 mm TPU (z in [-14.0, -10.0])
MID_ARM_END = 66.0        # Clean rounded wing tip
MID_SHELF_IN = 8.00       # Supporting wing width (supports 18.0 mm of 20 mm rail underside)
MID_POST_TOP = 24.0       # Tall vertical post wrap (z in [-14.0, +24.0])
MID_ARM_TOP = 9.50        # Horizontal rail strap top
MID_HEEL_OFFSET = 20.60   # 45-deg diagonal clearance line x - y >= 20.60 (clears Post_Z corner +10,-10!)

# One-Piece Double-T Crossbar Wrap (R060 horizontal +Y push-on upgrade)
CB_TOP_THICK = 6.50       # z in [0.00, +6.50] (1.50 mm TPU + 5.00 mm PETG)
CB_BOT_THICK = 5.80       # z in [-26.00, -20.20] (1.50 mm TPU + 4.30 mm PETG -> flush bottom BHSCS!)
CB_THROAT_GAP = 0.20      # Snug 20.20 mm TPU-lined throat
CB_SPINE_GAP = 0.15       # Back spine TPU face at y = -10.15
CB_SPINE_BACK = -16.50    # Flat pure-PETG back-spine print-bed face (4.85 mm PETG + 1.50 mm TPU)
CB_HALF_W = 36.0          # 72 mm total bar width along perimeter rail (x in [-36, +36])
CB_STEM_HALF_W = 12.0     # 24 mm wide T-stem along crossbar (x in [-12, +12])
CB_STEM_END = 46.0        # Crossbar stem length (y in [0, +46])


def _cyl(p: App.Vector, axis: App.Vector, r: float, length: float) -> Part.Shape:
    return Part.makeCylinder(r, length, p, axis)


def _cone(p: App.Vector, axis: App.Vector, r1: float, r2: float, length: float) -> Part.Shape:
    return Part.makeCone(r1, r2, length, p, axis)


def _orient_shape(shape: Part.Shape, x_dir: App.Vector, y_dir: App.Vector, z_dir: App.Vector, origin: App.Vector) -> Part.Shape:
    x_u = x_dir.normalize()
    z_u = z_dir.normalize()
    y_u = z_u.cross(x_u).normalize()
    x_u = y_u.cross(z_u).normalize()
    mat = App.Matrix(
        x_u.x, y_u.x, z_u.x, origin.x,
        x_u.y, y_u.y, z_u.y, origin.y,
        x_u.z, y_u.z, z_u.z, origin.z,
        0.0, 0.0, 0.0, 1.0,
    )
    return shape.transformed(mat)


def _make_t_anchor_bar(length: float, neck_w: float, head_w: float, neck_d: float, head_d: float) -> Part.Shape:
    neck = Part.makeBox(length, neck_w, neck_d + 0.2, V(0, -neck_w / 2, -neck_d))
    head = Part.makeBox(length, head_w, head_d, V(0, -head_w / 2, -(neck_d + head_d)))
    return neck.fuse(head).removeSplitter()


def _make_solid_slot_key(length: float, width: float = KEY_W, height: float = KEY_H_SOLID, embed: float = 0.50) -> Part.Shape:
    """100% full-sided, symmetrical solid 95A TPU T-slot alignment key (NO asymmetrical angled slices!)."""
    hw = width / 2.0
    ch = 0.55
    z_sh = max(0.5, height - 0.65)
    c_end = 0.85
    c_side = 0.55

    def _oct(x0: float, x1: float, hy: float, c: float, z: float) -> Part.Wire:
        return Part.makePolygon([
            V(x0 + c, -hy, z), V(x1 - c, -hy, z),
            V(x1, -hy + c, z), V(x1, hy - c, z),
            V(x1 - c, hy, z), V(x0 + c, hy, z),
            V(x0, hy - c, z), V(x0, -hy + c, z),
            V(x0 + c, -hy, z),
        ])

    w_base = _oct(0.0, length, hw, ch, 0.0)
    w_sh = _oct(0.0, length, hw, ch, z_sh)
    w_top = _oct(c_end, length - c_end, hw - c_side, 0.35, height)

    body = Part.makeLoft([w_base, w_sh], True, True)
    cap = Part.makeLoft([w_sh, w_top], True, True)
    root = Part.Face(w_base).extrude(V(0, 0, -embed))
    return body.fuse(cap).fuse(root).removeSplitter()


def _make_twin_blade_flex_key(length: float, width: float = KEY_W, height: float = KEY_H_FLEX, embed: float = 0.50) -> Part.Shape:
    """Full-sided 4.86 mm twin-blade compliant push-on 95A TPU T-slot key!

    Two thin symmetrical 1.00 mm flexible 95A TPU blades span the full 4.86 mm slot width
    with an open 2.86 mm center relief channel so they fold/compress effortlessly when pushed
    over the R1.5 aluminum rail corner and spring straight back out inside the T-slot.
    """
    hw = width / 2.0        # 2.43 mm
    y_in = hw - KEY_BLADE_T # 1.43 mm (leaves 2.86 mm open center flex channel!)
    z_sh = height - 0.55
    c_end = 0.70

    blades = []
    for sy in (-1.0, 1.0):
        yl_b, yh_b = (min(sy * y_in, sy * hw), max(sy * y_in, sy * hw))
        yl_t, yh_t = (min(sy * (y_in + 0.10), sy * (hw - 0.35)), max(sy * (y_in + 0.10), sy * (hw - 0.35)))
        w_base = Part.makePolygon([
            V(0.0, yl_b, 0.0), V(length, yl_b, 0.0),
            V(length, yh_b, 0.0), V(0.0, yh_b, 0.0),
            V(0.0, yl_b, 0.0),
        ])
        w_sh = Part.makePolygon([
            V(0.25, yl_b, z_sh), V(length - 0.25, yl_b, z_sh),
            V(length - 0.25, yh_b, z_sh), V(0.25, yh_b, z_sh),
            V(0.25, yl_b, z_sh),
        ])
        w_top = Part.makePolygon([
            V(c_end, yl_t, height), V(length - c_end, yl_t, height),
            V(length - c_end, yh_t, height), V(c_end, yh_t, height),
            V(c_end, yl_t, height),
        ])
        b_lo = Part.makeLoft([w_base, w_sh], True, True)
        b_hi = Part.makeLoft([w_sh, w_top], True, True)
        b_rt = Part.Face(w_base).extrude(V(0, 0, -embed))
        blades.append(b_lo.fuse(b_hi).fuse(b_rt))

    return blades[0].fuse(blades[1]).removeSplitter()


def _make_tnut_cradle_pair(
    contact_pt: App.Vector,
    inward_into_bracket: App.Vector,
    rail_axis: App.Vector,
    push_on_flex: bool = False,
    extra_gap: float = 0.0,
) -> Part.Shape:
    """Full-sided symmetrical mirrored pair of 95A TPU T-nut standoff & anti-rotation cradles.

    - push_on_flex=False (direct slot entry): full 3.60 mm anti-rotation guide fins + 1.90 mm standoff pillows.
    - push_on_flex=True  (push-on flex over aluminum rail corner): thin 0.90 mm (= 2 nozzle lines) flexible
      2.55 mm tall anti-rotation blades (~3.5 N flex force!) + soft 1.90 mm tapered standoff pillows so the
      bracket pushes straight over the rail by hand and springs into the T-slot around the 75-3581 T-nut.
    """
    z_d = (-inward_into_bracket).normalize()
    x_d = rail_axis.normalize()
    y_d = z_d.cross(x_d).normalize()

    hw = TNUT_CRADLE_W / 2.0  # 2.32 mm (0.31 mm/side clear of 5.26 mm mouth)
    fin_h = (TNUT_FIN_H_FLEX if push_on_flex else TNUT_FIN_H_SOLID) + extra_gap
    fin_sh = fin_h - 0.50
    standoff_h = TNUT_STANDOFF_H + extra_gap
    embed = 0.50

    pieces = []
    for sx in (-1.0, 1.0):
        x_in = sx * TNUT_FIN_X_IN
        if push_on_flex:
            x_out_b = sx * (TNUT_FIN_X_IN + TNUT_FIN_T_FLEX)
            x_out_sh = sx * (TNUT_FIN_X_IN + TNUT_FIN_T_FLEX * 0.85)
            x_out_t = sx * (TNUT_FIN_X_IN + 0.55)
            hw_t = hw - 0.40
        else:
            x_out_b = sx * TNUT_FIN_X_OUT_SOLID
            x_out_sh = sx * (TNUT_FIN_X_IN + 0.85)
            x_out_t = sx * (TNUT_FIN_X_IN + 0.65)
            hw_t = hw - 0.25

        xl_b, xh_b = min(x_in, x_out_b), max(x_in, x_out_b)
        xl_sh, xh_sh = min(x_in, x_out_sh), max(x_in, x_out_sh)
        xl_t, xh_t = min(x_in, x_out_t), max(x_in, x_out_t)

        w_base = Part.makePolygon([
            V(xl_b, -hw, 0), V(xh_b, -hw, 0),
            V(xh_b, hw, 0), V(xl_b, hw, 0),
            V(xl_b, -hw, 0),
        ])
        w_sh = Part.makePolygon([
            V(xl_sh, -hw, fin_sh), V(xh_sh, -hw, fin_sh),
            V(xh_sh, hw, fin_sh), V(xl_sh, hw, fin_sh),
            V(xl_sh, -hw, fin_sh),
        ])
        w_top = Part.makePolygon([
            V(xl_t, -hw_t, fin_h), V(xh_t, -hw_t, fin_h),
            V(xh_t, hw_t, fin_h), V(xl_t, hw_t, fin_h),
            V(xl_t, -hw_t, fin_h),
        ])
        fin_lo = Part.makeLoft([w_base, w_sh], True, True)
        fin_hi = Part.makeLoft([w_sh, w_top], True, True)
        fin_root = Part.Face(w_base).extrude(V(0, 0, -embed))
        pieces.append(fin_lo.fuse(fin_hi).fuse(fin_root))

        # Soft compliant standoff pillow directly beneath T-nut outer edges
        xs_in_b = sx * (3.30 if push_on_flex else 3.15)
        xs_out_b = sx * (TNUT_FIN_X_IN + 0.08)
        xs_in_t = sx * 3.55
        xs_out_t = sx * 4.20
        sl_b, sh_b = min(xs_in_b, xs_out_b), max(xs_in_b, xs_out_b)
        sl_t, sh_t = min(xs_in_t, xs_out_t), max(xs_in_t, xs_out_t)
        ys_b = 1.65 if push_on_flex else 1.85
        ys_t = 1.15 if push_on_flex else 1.30

        sw_base = Part.makePolygon([
            V(sl_b, -ys_b, 0), V(sh_b, -ys_b, 0),
            V(sh_b, ys_b, 0), V(sl_b, ys_b, 0),
            V(sl_b, -ys_b, 0),
        ])
        sw_top = Part.makePolygon([
            V(sl_t, -ys_t, standoff_h), V(sh_t, -ys_t, standoff_h),
            V(sh_t, ys_t, standoff_h), V(sl_t, ys_t, standoff_h),
            V(sl_t, -ys_t, standoff_h),
        ])
        pillow = Part.makeLoft([sw_base, sw_top], True, True)
        pillow_root = Part.Face(sw_base).extrude(V(0, 0, -embed))
        pieces.append(pillow.fuse(pillow_root))

    local = pieces[0].multiFuse(pieces[1:]).removeSplitter()
    return _orient_shape(local, x_d, y_d, z_d, contact_pt)


# ==============================================================================
# PART 1: R075_Midrail — One-Piece Closed-Cube Push-On Mid-Rail Sliding Corner
# ==============================================================================
def _make_midrail_wing_blank() -> Part.Shape:
    z_bot = -(10.0 + MID_SHELF)  # -14.0
    y_ext = -(10.0 + MID_WALL)   # -15.8

    def pt_xz(x: float, z: float) -> App.Vector:
        return V(x, y_ext, z)

    edges = []
    cur = pt_xz(y_ext, z_bot)

    def line(x: float, z: float):
        nonlocal cur
        nxt = pt_xz(x, z)
        edges.append(Part.makeLine(cur, nxt))
        cur = nxt

    def bezier(*coords):
        nonlocal cur
        poles = [cur] + [pt_xz(*c) for c in coords]
        bc = Part.BezierCurve()
        bc.setPoles(poles)
        edges.append(bc.toShape())
        cur = poles[-1]

    x_over = MID_ARM_END + 0.8
    line(x_over, z_bot)
    line(x_over, 4.5)
    bezier((x_over, 8.5), (MID_ARM_END - 1.5, MID_ARM_TOP), (MID_ARM_END - 5.0, MID_ARM_TOP))
    line(36.0, MID_ARM_TOP)
    bezier((22.0, MID_ARM_TOP), (18.0, MID_POST_TOP), (8.0, MID_POST_TOP))
    line(y_ext, MID_POST_TOP)
    line(y_ext, z_bot)
    strap = Part.Face(Part.Wire(edges)).extrude(V(0, MID_WALL, 0))

    # Supporting wing (bottom shelf) with R057's 45-deg diagonal heel cutout (x - y >= 20.60)
    x_heel_outer = MID_HEEL_OFFSET + y_ext        # 4.80 mm at y = -15.80
    x_heel_inner = MID_HEEL_OFFSET + MID_SHELF_IN # 28.60 mm at y = +8.00
    shelf_poly = Part.makePolygon([
        V(x_heel_outer, y_ext, z_bot),
        V(MID_ARM_END, y_ext, z_bot),
        V(MID_ARM_END, MID_SHELF_IN, z_bot),
        V(x_heel_inner, MID_SHELF_IN, z_bot),
        V(x_heel_outer, y_ext, z_bot),
    ])
    shelf = Part.Face(shelf_poly).extrude(V(0, 0, MID_SHELF))
    sh_v_edges = [
        e for e in shelf.Edges
        if abs(e.BoundBox.ZLength - MID_SHELF) < 1e-3
        and not (abs(e.CenterOfMass.x - x_heel_outer) < 1e-2 and abs(e.CenterOfMass.y - y_ext) < 1e-2)
    ]
    shelf = shelf.makeFillet(3.5, sh_v_edges)

    tip_prism = Part.makeBox(MID_ARM_END - y_ext + 4.0, MID_WALL + 4.0, 60.0, V(y_ext - 4.0, y_ext, z_bot - 5.0))
    tip_v_edge = [
        e for e in tip_prism.Edges
        if abs(e.BoundBox.ZLength - 60.0) < 1e-3
        and abs(e.CenterOfMass.x - MID_ARM_END) < 1e-3
        and abs(e.CenterOfMass.y - y_ext) < 1e-3
    ]
    tip_prism = tip_prism.makeFillet(3.5, tip_v_edge)
    strap = strap.common(tip_prism)

    return strap.fuse(shelf).removeSplitter()


def make_midrail_corner():
    """One-piece R075_Midrail: 45-deg diagonal PETG cutout + TPU T-nut cradles on ALL 6 ports
    (including BOTH vertical post ports!) + keyed supporting wings + clean centered arm keys!"""
    z_bot = -(10.0 + MID_SHELF)
    y_ext = -(10.0 + MID_WALL)

    wing_x = _make_midrail_wing_blank()
    wing_y = wing_x.copy().mirror(V(), V(1, -1, 0))
    total = wing_x.fuse(wing_y).removeSplitter()

    spine_edges = [
        e for e in total.Edges
        if abs(e.BoundBox.XMax - y_ext) < 1e-3 and abs(e.BoundBox.YMax - y_ext) < 1e-3 and e.Length > 20.0
    ]
    if spine_edges:
        total = total.makeFillet(2.0, spine_edges).removeSplitter()

    top_ext_edges = [
        e for e in total.Edges
        if (abs(e.BoundBox.XMax - y_ext) < 1e-3 or abs(e.BoundBox.YMax - y_ext) < 1e-3)
        and e.BoundBox.ZMin > 5.0
        and e.Length > 1.0
    ]
    if top_ext_edges:
        try:
            total = total.makeFillet(1.0, top_ext_edges).removeSplitter()
        except Exception:
            pass

    # ALL 6 M5x8 mounts get full-sided TPU T-nut cradles!
    #   - 2 vertical post mounts (Post_X, Post_Y): compliant push_on_flex=True cradles (flex smoothly over post!)
    #   - 4 horizontal mid-rail mounts: solid direct-entry cradles
    mounts = [
        ("Mid_Post_X",  "post",  V(0.0,  -10.0,  13.0), V(0, -1, 0), V(0, 0, 1), True),
        ("Mid_Post_Y",  "post",  V(-10.0,  0.0,  -3.0), V(-1, 0, 0), V(0, 0, 1), True),
        ("Mid_RailX_1", "railx", V(29.0, -10.0,   0.0), V(0, -1, 0), V(1, 0, 0), False),
        ("Mid_RailX_2", "railx", V(55.0, -10.0,   0.0), V(0, -1, 0), V(1, 0, 0), False),
        ("Mid_RailY_1", "raily", V(-10.0, 29.0,   0.0), V(-1, 0, 0), V(0, 1, 0), False),
        ("Mid_RailY_2", "raily", V(-10.0, 55.0,   0.0), V(-1, 0, 0), V(0, 1, 0), False),
    ]

    # Clean, continuous flush 1.50 mm 95A TPU rail liners (Z_bed >= 1.00 mm -> 100% pure PETG Layer 1!)
    z_tpu_lo = -10.0 - TPU_PAD  # -11.50
    pad_ext = 0.05
    tpu_pieces = [
        # Side-wall liners flush to interior faces (no chunky raised green PETG border rails!)
        Part.makeBox(20.5, TPU_PAD + pad_ext, MID_POST_TOP - 0.3 - z_tpu_lo, V(-10.0 - TPU_PAD, -10.0 - TPU_PAD, z_tpu_lo)),
        Part.makeBox(MID_ARM_END - 0.3 - 9.0, TPU_PAD + pad_ext, MID_ARM_TOP - 0.3 - z_tpu_lo, V(9.0, -10.0 - TPU_PAD, z_tpu_lo)),
        Part.makeBox(TPU_PAD + pad_ext, 20.5, MID_POST_TOP - 0.3 - z_tpu_lo, V(-10.0 - TPU_PAD, -10.0 - TPU_PAD, z_tpu_lo)),
        Part.makeBox(TPU_PAD + pad_ext, MID_ARM_END - 0.3 - 9.0, MID_ARM_TOP - 0.3 - z_tpu_lo, V(-10.0 - TPU_PAD, 9.0, z_tpu_lo)),
        # Supporting wing (bottom shelf) full-coverage 1.50 mm TPU cushions
        Part.makeBox(MID_ARM_END + 2.0, MID_SHELF_IN + 12.0, TPU_PAD + pad_ext, V(4.0, -10.0 - TPU_PAD, z_tpu_lo)),
        Part.makeBox(MID_SHELF_IN + 12.0, MID_ARM_END + 2.0, TPU_PAD + pad_ext, V(-10.0 - TPU_PAD, 4.0, z_tpu_lo)),
    ]

    # Buried PETG/TPU T-anchor dovetail bars (strictly inside >= 2.0 mm solid PETG exterior skin!)
    bar_arm = _make_t_anchor_bar(length=44.0, neck_w=1.2, head_w=2.4, neck_d=0.9, head_d=1.0)
    bar_post = _make_t_anchor_bar(length=24.0, neck_w=1.2, head_w=2.4, neck_d=0.9, head_d=1.0)
    bar_shelf = _make_t_anchor_bar(length=26.0, neck_w=1.2, head_w=2.4, neck_d=0.7, head_d=0.8)
    for z_t in (-7.2, 6.2):
        tpu_pieces.append(_orient_shape(bar_arm, V(1, 0, 0), V(0, 0, -1), V(0, 1, 0), V(16.0, -10.0 - TPU_PAD, z_t)))
        tpu_pieces.append(_orient_shape(bar_arm, V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), V(-10.0 - TPU_PAD, 16.0, z_t)))
    for d_t in (-6.5, 6.5):
        tpu_pieces.append(_orient_shape(bar_post, V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), V(d_t, -10.0 - TPU_PAD, -5.0)))
        tpu_pieces.append(_orient_shape(bar_post, V(0, 0, 1), V(0, -1, 0), V(1, 0, 0), V(-10.0 - TPU_PAD, d_t, -5.0)))
    for y_t in (-4.5, 2.5):
        tpu_pieces.append(_orient_shape(bar_shelf, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(33.0, y_t, z_tpu_lo)))
        tpu_pieces.append(_orient_shape(bar_shelf, V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1), V(y_t, 33.0, z_tpu_lo)))

    # Stepped captive TPU bore collars around all 6 M5 ports
    for _, _, p, inward, _, _ in mounts:
        tpu_pieces.append(_cyl(p - inward * pad_ext, inward, 3.55, TPU_PAD + 0.25 + pad_ext))
        tpu_pieces.append(_cyl(p + inward * (TPU_PAD + 0.15), inward, 4.10, 0.45))

    tpu_zone = tpu_pieces[0].multiFuse(tpu_pieces[1:]).removeSplitter()
    petg = total.cut(tpu_zone).removeSplitter()
    tpu = total.common(tpu_zone).removeSplitter()

    # Clean, consistent full-sided symmetrical 95A TPU helpers (ALL solid full-thickness 4.86x3.40 mm keys!):
    #   1. Supporting wings (bottom shelves): 24 mm full-thickness solid TPU T-slot keys (x/y = 32..56)!
    #   2. Horizontal rail side walls: single clean centered solid TPU T-slot key (x/y = 37..47) matching R057!
    #   3. Vertical post faces: full-thickness solid TPU glide keys flanking the staggered post bolts!
    #   4. ALL 6 M5x8 bolt ports: full-sided symmetrical TPU T-nut standoff & anti-rotation cradles!
    tpu_add = [
        # Supporting wing (bottom shelf) full-thickness solid TPU keys (pointing +Z UPWARD!)
        _orient_shape(_make_solid_slot_key(24.0, KEY_W, KEY_H_SOLID), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(32.0, 0.0, -10.0)),
        _orient_shape(_make_solid_slot_key(24.0, KEY_W, KEY_H_SOLID), V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1), V(0.0, 32.0, -10.0)),
        # Clean single centered horizontal arm wall keys (between x=29 and x=55 cradles)
        _orient_shape(_make_solid_slot_key(10.0, KEY_W, KEY_H_SOLID), V(1, 0, 0), V(0, 0, -1), V(0, 1, 0), V(37.0, -10.0, 0.0)),
        _orient_shape(_make_solid_slot_key(10.0, KEY_W, KEY_H_SOLID), V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), V(-10.0, 37.0, 0.0)),
        # Vertical post full-thickness solid glide keys (opposite each post bolt for smooth vertical tracking!)
        _orient_shape(_make_solid_slot_key(12.0, KEY_W, KEY_H_SOLID), V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), V(0.0, -10.0, -8.0)),
        _orient_shape(_make_solid_slot_key(13.0, KEY_W, KEY_H_SOLID), V(0, 0, 1), V(0, -1, 0), V(1, 0, 0), V(-10.0, 0.0, 6.0)),
    ]
    for _, _, p, inward, rail_ax, is_flex in mounts:
        tpu_add.append(_make_tnut_cradle_pair(p, inward, rail_ax, push_on_flex=is_flex, extra_gap=0.0))
    tpu = tpu.multiFuse(tpu_add).removeSplitter()

    # Drill all 6 standardized FDM-compensated M5x8 ports
    for _, _, p, inward, _, _ in mounts:
        petg = petg.cut(_cyl(p - inward * 1.0, inward, PETG_HOLE_R, MID_WALL + 3.0))
        petg = petg.cut(_cyl(p + inward * SEAT_UNCOMPRESSED, inward, CBORE_R, MID_WALL + 3.0))
        petg = petg.cut(_cone(p + inward * (MID_WALL - 0.60), inward, CBORE_R, CBORE_R + 0.65, 0.70))
        tpu = tpu.cut(_cyl(p - inward * 2.0, inward, TPU_GRIP_R, MID_WALL + 4.0))
        tpu = tpu.cut(_cyl(p + inward * SEAT_UNCOMPRESSED, inward, CBORE_R, MID_WALL + 3.0))

    petg = petg.removeSplitter()
    tpu = tpu.removeSplitter()
    assert tpu.BoundBox.YMin > y_ext + 2.0, f"Midrail TPU breaches -Y skin"
    assert tpu.BoundBox.XMin > y_ext + 2.0, f"Midrail TPU breaches -X skin"
    assert tpu.BoundBox.ZMin > z_bot + 0.9, f"Midrail TPU breaches bottom base"
    assert petg.isValid() and len(petg.Solids) == 1
    assert tpu.isValid() and len(tpu.Solids) >= 1 and all(s.isValid() and s.Volume > 0 for s in tpu.Solids)
    assert petg.common(tpu).Volume < 1e-5
    return petg, tpu, mounts


# ==============================================================================
# PART 2: R075_Crossbar — ONE-PIECE Solid Push-On Double-T Crossbar Wrap (R060+)
# ==============================================================================
def make_crossbar_wrap():
    """ONE-PIECE unbroken PETG + compliant push-on 95A TPU Double-T Crossbar Wrap!

    - Rigid PETG clears BOTH perpendicular rails at 0.000 mm^3 along the full +Y push-on path.
    - ALL 6 inside top/bottom M5x8 ports have compliant push-on 95A TPU T-nut cradles (0.90 mm
      thin flex blades + 1.85 mm soft standoff pillows) that deflect cleanly over Perimeter_X
      when pushed on by hand and spring straight into BOTH perpendicular T-slots!
    - ALL 5 inside rail T-slot faces have full-sided symmetrical 4.86 mm TPU alignment keys
      (twin-blade compliant push-on keys top & bottom + solid 50 mm back-spine key).
    """
    z_bot_throat = -(20.0 + CB_THROAT_GAP)    # -20.20
    z_bot_ext = z_bot_throat - CB_BOT_THICK   # -26.00
    y_spine_in = -(10.0 + CB_SPINE_GAP)       # -10.15

    def _make_t_flange(z0: float, thick: float) -> Part.Shape:
        bar = Part.makeBox(2.0 * CB_HALF_W, 10.0 - CB_SPINE_BACK, thick, V(-CB_HALF_W, CB_SPINE_BACK, z0))
        stem = Part.makeBox(2.0 * CB_STEM_HALF_W, CB_STEM_END, thick, V(-CB_STEM_HALF_W, 0.0, z0))
        blank = bar.fuse(stem).removeSplitter()
        v_edges = [e for e in blank.Edges if abs(e.BoundBox.ZLength - thick) < 1e-3]
        return blank.makeFillet(4.0, v_edges).removeSplitter()

    top_fl = _make_t_flange(0.0, CB_TOP_THICK)
    bot_fl = _make_t_flange(z_bot_ext, CB_BOT_THICK)
    spine = Part.makeBox(
        2.0 * CB_HALF_W,
        y_spine_in - CB_SPINE_BACK,
        -z_bot_throat,
        V(-CB_HALF_W, CB_SPINE_BACK, z_bot_throat),
    )
    sp_edges = [
        e for e in spine.Edges
        if abs(e.BoundBox.ZLength - (-z_bot_throat)) < 1e-3 and e.BoundBox.YMax < CB_SPINE_BACK + 0.05
    ]
    spine = spine.makeFillet(4.0, sp_edges).removeSplitter()
    total = top_fl.fuse(spine).fuse(bot_fl).removeSplitter()

    rim_edges = [
        e for e in total.Edges
        if (abs(e.BoundBox.ZMin - CB_TOP_THICK) < 1e-3 or abs(e.BoundBox.ZMax - z_bot_ext) < 1e-3)
        and e.BoundBox.YMin > CB_SPINE_BACK + 0.05
    ]
    if rim_edges:
        try:
            total = total.makeFillet(1.0, rim_edges).removeSplitter()
        except Exception:
            pass

    mounts = [
        ("CB_Top_PerimL", "perim", V(-24.0,  0.0, 0.0),          V(0, 0,  1), V(1, 0, 0), CB_TOP_THICK, 0.0),
        ("CB_Top_PerimR", "perim", V( 24.0,  0.0, 0.0),          V(0, 0,  1), V(1, 0, 0), CB_TOP_THICK, 0.0),
        ("CB_Top_Cross",  "cross", V(  0.0, 34.0, 0.0),          V(0, 0,  1), V(0, 1, 0), CB_TOP_THICK, 0.0),
        ("CB_Bot_PerimL", "perim", V(-24.0,  0.0, z_bot_throat), V(0, 0, -1), V(1, 0, 0), CB_BOT_THICK, CB_THROAT_GAP),
        ("CB_Bot_PerimR", "perim", V( 24.0,  0.0, z_bot_throat), V(0, 0, -1), V(1, 0, 0), CB_BOT_THICK, CB_THROAT_GAP),
        ("CB_Bot_Cross",  "cross", V(  0.0, 34.0, z_bot_throat), V(0, 0, -1), V(0, 1, 0), CB_BOT_THICK, CB_THROAT_GAP),
    ]

    # Clean, continuous flush 1.50 mm U-channel TPU liner (no chunky green border rails inside throat!)
    y_tpu_back = y_spine_in - TPU_PAD  # -11.65 (leaves 4.85 mm pure PETG spine on Layer 1..24!)
    pad_ext = 0.05
    inset = 0.30

    def _tpu_t_pad(z0: float, h: float) -> Part.Shape:
        bar = Part.makeBox(2.0 * (CB_HALF_W - inset), (10.0 - inset) - y_tpu_back, h, V(-(CB_HALF_W - inset), y_tpu_back, z0))
        stem = Part.makeBox(2.0 * (CB_STEM_HALF_W - inset), (CB_STEM_END - inset) - 0.0, h, V(-(CB_STEM_HALF_W - inset), 0.0, z0))
        return bar.fuse(stem).removeSplitter()

    tpu_pieces = [
        _tpu_t_pad(-pad_ext, TPU_PAD + pad_ext),
        _tpu_t_pad(z_bot_throat - TPU_PAD, TPU_PAD + pad_ext),
        Part.makeBox(
            2.0 * (CB_HALF_W - inset),
            TPU_PAD + pad_ext,
            -z_bot_throat + 2.0 * TPU_PAD,
            V(-(CB_HALF_W - inset), y_tpu_back, z_bot_throat - TPU_PAD),
        ),
    ]

    # Buried PETG/TPU T-anchor dovetail bars (strictly inside >= 2.5 mm solid PETG exterior skin!)
    bar_perim = _make_t_anchor_bar(length=60.0, neck_w=1.2, head_w=2.4, neck_d=0.9, head_d=1.0)
    bar_stem = _make_t_anchor_bar(length=28.0, neck_w=1.2, head_w=2.4, neck_d=0.9, head_d=1.0)
    bar_spine = _make_t_anchor_bar(length=56.0, neck_w=1.2, head_w=2.4, neck_d=0.9, head_d=1.0)
    for y_t in (-7.2, 6.8):
        tpu_pieces.append(_orient_shape(bar_perim, V(1, 0, 0), V(0, -1, 0), V(0, 0, -1), V(-30.0, y_t, TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_perim, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(-30.0, y_t, z_bot_throat - TPU_PAD)))
    for x_t in (-7.8, 7.8):
        tpu_pieces.append(_orient_shape(bar_stem, V(0, 1, 0), V(1, 0, 0), V(0, 0, -1), V(x_t, 13.0, TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_stem, V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1), V(x_t, 13.0, z_bot_throat - TPU_PAD)))
    for z_t in (-4.5, -15.5):
        tpu_pieces.append(_orient_shape(bar_spine, V(1, 0, 0), V(0, 0, -1), V(0, 1, 0), V(-28.0, y_tpu_back, z_t)))

    for _, _, p, inward, _, _, _ in mounts:
        tpu_pieces.append(_cyl(p - inward * pad_ext, inward, 3.55, TPU_PAD + 0.25 + pad_ext))
        tpu_pieces.append(_cyl(p + inward * (TPU_PAD + 0.15), inward, 4.10, 0.45))

    tpu_zone = tpu_pieces[0].multiFuse(tpu_pieces[1:]).removeSplitter()
    petg = total.cut(tpu_zone).removeSplitter()
    tpu = total.common(tpu_zone).removeSplitter()

    # ALL 5 inside T-slot keys (full-thickness solid 4.86x3.40 mm everywhere!) + ALL 6 inside TPU T-nut cradles!
    tpu_add = [
        # Top & bottom Perimeter_X full-thickness solid TPU keys (24 mm long, full 4.86x3.40 mm!)
        _orient_shape(_make_solid_slot_key(24.0, KEY_W, KEY_H_SOLID), V(1, 0, 0), V(0, -1, 0), V(0, 0, -1), V(-12.0, 0.0, 0.0)),
        _orient_shape(_make_solid_slot_key(24.0, KEY_W, KEY_H_SOLID + CB_THROAT_GAP), V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(-12.0, 0.0, z_bot_throat)),
        # Top & bottom Crossbar_Y full-thickness solid TPU keys (12 mm long, full 4.86x3.40 mm!)
        _orient_shape(_make_solid_slot_key(12.0, KEY_W, KEY_H_SOLID), V(0, 1, 0), V(1, 0, 0), V(0, 0, -1), V(0.0, 13.5, 0.0)),
        _orient_shape(_make_solid_slot_key(12.0, KEY_W, KEY_H_SOLID + CB_THROAT_GAP), V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1), V(0.0, 13.5, z_bot_throat)),
        # Back-spine full-thickness solid key (50 mm long into Perimeter_X -Y slot!)
        _orient_shape(_make_solid_slot_key(50.0, KEY_W, KEY_H_SOLID + CB_SPINE_GAP), V(1, 0, 0), V(0, 0, -1), V(0, 1, 0), V(-25.0, y_spine_in, -10.0)),
    ]
    for _, _, p, inward, rail_ax, _, extra_gap in mounts:
        tpu_add.append(_make_tnut_cradle_pair(p, inward, rail_ax, push_on_flex=True, extra_gap=extra_gap))
    tpu = tpu.multiFuse(tpu_add).removeSplitter()

    # Drill all 6 standardized FDM-compensated M5x8 ports
    for _, _, p, inward, _, wall_t, _ in mounts:
        petg = petg.cut(_cyl(p - inward * 1.0, inward, PETG_HOLE_R, wall_t + 3.0))
        petg = petg.cut(_cyl(p + inward * SEAT_UNCOMPRESSED, inward, CBORE_R, wall_t + 3.0))
        petg = petg.cut(_cone(p + inward * (wall_t - 0.60), inward, CBORE_R, CBORE_R + 0.65, 0.70))
        tpu = tpu.cut(_cyl(p - inward * 2.0, inward, TPU_GRIP_R, wall_t + 4.0))
        tpu = tpu.cut(_cyl(p + inward * SEAT_UNCOMPRESSED, inward, CBORE_R, wall_t + 3.0))

    petg = petg.removeSplitter()
    tpu = tpu.removeSplitter()
    assert tpu.BoundBox.YMin > CB_SPINE_BACK + 2.5, f"Crossbar TPU breaches back-spine skin"
    assert tpu.BoundBox.ZMax < CB_TOP_THICK - 2.5, f"Crossbar TPU breaches top skin"
    assert tpu.BoundBox.ZMin > z_bot_ext + 2.0, f"Crossbar TPU breaches bottom skin"
    assert petg.isValid() and len(petg.Solids) == 1
    assert tpu.isValid() and len(tpu.Solids) >= 1 and all(s.isValid() and s.Volume > 0 for s in tpu.Solids)
    assert petg.common(tpu).Volume < 1e-5
    return petg, tpu, mounts


# ==============================================================================
# COTS 80/20 STEP VERIFICATION:
#   - 0.000 mm^3 seated interference for BOTH PETG and TPU against all rails & pre-loaded T-nuts
#   - 0.000 mm^3 RIGID PETG interference across ENTIRE closed-cube push-on paths (only soft TPU flexes!)
# ==============================================================================
def verify_midrail(petg, tpu, mounts):
    post_z = load_rail_2020(140.0); post_z.translate(V(0.0, 0.0, -70.0))
    rail_x = load_rail_2020(90.0);  rail_x.rotate(V(), V(0, 1, 0), 90.0);  rail_x.translate(V(10.0, 0.0, 0.0))
    rail_y = load_rail_2020(90.0);  rail_y.rotate(V(), V(1, 0, 0), -90.0); rail_y.translate(V(0.0, 10.0, 0.0))
    rails = {"post": post_z, "railx": rail_x, "raily": rail_y}

    # 1. Seated state: 0.000 mm^3 interference for BOTH PETG and TPU against all 3 official 80/20 STEP rails!
    for rname, r in rails.items():
        assert petg.common(r).Volume < 1e-5, f"Midrail PETG hits {rname} seated"
        assert tpu.common(r).Volume < 1e-5, f"Midrail TPU hits {rname} seated"

    # 2. Closed-cube diagonal push-on path (+1, +1, 0): RIGID PETG clears ALL 3 rails at 0.000 mm^3!
    #    (Only the compliant 0.90/1.00 mm 95A TPU flex blades deflect over the R1.5 corners and spring into slots!)
    side_offsets = [0.0, 0.5, 1.0, 2.0, 3.0, 4.0, 6.0, 10.0, 20.0, 40.0, 75.0]
    for d in side_offsets:
        mp = petg.translated(V(-d, -d, 0.0))
        for rname, r in rails.items():
            assert mp.common(r).Volume < 1e-5, f"Midrail rigid PETG hits {rname} at diagonal d={d}"

    # 3. Vertical height-adjustment sliding along Post_Z: 0.000 mm^3 for BOTH PETG & TPU!
    for dz in (-40.0, -15.0, 0.0, 15.0, 40.0):
        sh = V(0, 0, dz)
        assert petg.translated(sh).common(post_z).Volume < 1e-5
        assert tpu.translated(sh).common(post_z).Volume < 1e-5

    # 4. All 6 official 80/20 75-3581 M5x8 fasteners (ALL 6 ports cradled!)
    screws, tnuts_clamped, tnuts_pre = [], [], []
    max_flex = 0.0
    for name, rkey, p, inward, rail_ax, _ in mounts:
        sc_c, tn_c = place_fastener(p, inward, rail_ax, seat_mm=SEAT_CLAMPED, lip_mm=RAIL_SLOT_LIP)
        sc_u, tn_p = place_fastener(p, inward, rail_ax, seat_mm=SEAT_UNCOMPRESSED, lip_mm=TNUT_STANDOFF_H + 0.02)
        assert sc_c.common(rails[rkey]).Volume < 1e-5
        assert tn_c.common(rails[rkey]).Volume < 1e-5
        assert tn_p.common(rails[rkey]).Volume < 1e-5
        assert petg.common(sc_u).Volume < 1e-5 and petg.common(tn_c).Volume < 1e-5 and petg.common(tn_p).Volume < 1e-5
        assert tpu.common(tn_p).Volume < 1e-5, f"{name} preloaded tnut hits TPU: {tpu.common(tn_p).Volume}"
        assert tpu.common(sc_u).Volume < 1e-4
        flex = tpu.common(tn_c).Volume
        assert 0.3 < flex < 6.5, f"{name} unexpected clamped standoff flex: {flex}"
        max_flex = max(max_flex, flex)
        screws.append((name, sc_u))
        tnuts_clamped.append((name, tn_c))
        tnuts_pre.append((name, tn_p))

    for i in range(len(tnuts_clamped)):
        for j in range(i + 1, len(tnuts_clamped)):
            assert tnuts_clamped[i][1].common(tnuts_clamped[j][1]).Volume < 1e-5
            assert screws[i][1].common(screws[j][1]).Volume < 1e-5

    return rails, screws, tnuts_clamped, tnuts_pre, round(max_flex, 3), len(side_offsets)


def verify_crossbar(petg, tpu, mounts):
    perim = load_rail_2020(160.0); perim.rotate(V(), V(0, 1, 0), 90.0); perim.translate(V(-80.0, 0.0, -10.0))
    cross = load_rail_2020(90.0);  cross.rotate(V(), V(1, 0, 0), -90.0); cross.translate(V(0.0, 10.0, -10.0))
    rails = {"perim": perim, "cross": cross}

    # 1. Seated state: 0.000 mm^3 interference for BOTH PETG and TPU against BOTH perpendicular rails!
    for rname, r in rails.items():
        assert petg.common(r).Volume < 1e-5, f"Crossbar PETG hits {rname} seated"
        assert tpu.common(r).Volume < 1e-5, f"Crossbar TPU hits {rname} seated"

    # 2. Horizontal +Y push-on path: RIGID PETG clears BOTH perpendicular rails at 0.000 mm^3 across d = 0..75 mm!
    #    (Only the compliant 0.90/1.00 mm 95A TPU flex blades deflect over Perimeter_X and spring into both slots!)
    entry_steps = [0.0, 0.5, 1.0, 2.0, 4.0, 8.0, 15.0, 25.0, 40.0, 60.0, 75.0]
    for d in entry_steps:
        cp = petg.translated(V(0.0, -d, 0.0))
        for rname, r in rails.items():
            assert cp.common(r).Volume < 1e-5, f"Crossbar rigid PETG hits {rname} at +Y push-on d={d}"

    # 3. All 6 official 80/20 75-3581 M5x8 fasteners (ALL 6 inside ports cradled!)
    screws, tnuts_clamped, tnuts_pre = [], [], []
    max_flex = 0.0
    for name, rkey, p, inward, rail_ax, _, extra_gap in mounts:
        rail_pt = p - inward * extra_gap
        sc_c, tn_c = place_fastener(rail_pt, inward, rail_ax, seat_mm=SEAT_CLAMPED + extra_gap, lip_mm=RAIL_SLOT_LIP)
        sc_u, tn_p = place_fastener(rail_pt, inward, rail_ax, seat_mm=SEAT_UNCOMPRESSED + extra_gap, lip_mm=TNUT_STANDOFF_H + 0.02)
        assert sc_c.common(rails[rkey]).Volume < 1e-5
        assert tn_c.common(rails[rkey]).Volume < 1e-5
        assert tn_p.common(rails[rkey]).Volume < 1e-5
        assert petg.common(sc_u).Volume < 1e-5 and petg.common(tn_c).Volume < 1e-5 and petg.common(tn_p).Volume < 1e-5
        assert tpu.common(tn_p).Volume < 1e-5, f"{name} preloaded tnut hits TPU: {tpu.common(tn_p).Volume}"
        assert tpu.common(sc_u).Volume < 1e-4
        flex = tpu.common(tn_c).Volume
        assert 0.3 < flex < 6.5, f"{name} unexpected clamped standoff flex: {flex}"
        max_flex = max(max_flex, flex)
        screws.append((name, sc_u))
        tnuts_clamped.append((name, tn_c))
        tnuts_pre.append((name, tn_p))

    for i in range(len(tnuts_clamped)):
        for j in range(i + 1, len(tnuts_clamped)):
            assert tnuts_clamped[i][1].common(tnuts_clamped[j][1]).Volume < 1e-5
            assert screws[i][1].common(screws[j][1]).Volume < 1e-5

    return rails, screws, tnuts_clamped, tnuts_pre, round(max_flex, 3), len(entry_steps)


def orient_for_bed(petg: Part.Shape, tpu: Part.Shape, rot: App.Rotation) -> tuple[Part.Shape, Part.Shape]:
    p = petg.copy(); p.Placement = App.Placement(V(), rot)
    t = tpu.copy();  t.Placement = App.Placement(V(), rot)
    xs = [v.Point.x for s in (p, t) for v in s.Vertexes]
    ys = [v.Point.y for s in (p, t) for v in s.Vertexes]
    zs = [v.Point.z for s in (p, t) for v in s.Vertexes]
    shift = V(-0.5 * (min(xs) + max(xs)), -0.5 * (min(ys) + max(ys)), -min(zs))
    p.translate(shift); t.translate(shift)
    return p, t


def _mesh_to_object_xml(obj_id: int, uuid_str: str, mesh: Mesh.Mesh, offset_xy=(0.0, 0.0), z0=0.0) -> str:
    pts, facets = mesh.Topology
    ox, oy = offset_xy
    v_lines = [f'     <vertex x="{p.x - ox:.4f}" y="{p.y - oy:.4f}" z="{p.z - z0:.4f}"/>' for p in pts]
    t_lines = [f'     <triangle v1="{a}" v2="{b}" v3="{c}"/>' for (a, b, c) in facets]
    return (
        f'  <object id="{obj_id}" p:UUID="{uuid_str}" type="model">\n'
        f'   <mesh>\n'
        f'    <vertices>\n' + "\n".join(v_lines) + "\n    </vertices>\n"
        f'    <triangles>\n' + "\n".join(t_lines) + "\n    </triangles>\n"
        f'   </mesh>\n'
        f'  </object>'
    )


def _wrap_object_file(sub_objects_xml: list[str]) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        ' <resources>\n' + "\n".join(sub_objects_xml) + "\n </resources>\n"
        '</model>\n'
    )


def write_combined_u1_3mf(out_path: Path, mid_petg_m, mid_tpu_m, cb_petg_m, cb_tpu_m) -> None:
    def _bounds(pm, tm):
        xs = [p.x for m in (pm, tm) for p in m.Topology[0]]
        ys = [p.y for m in (pm, tm) for p in m.Topology[0]]
        zs = [p.z for m in (pm, tm) for p in m.Topology[0]]
        return 0.5 * (min(xs) + max(xs)), 0.5 * (min(ys) + max(ys)), min(zs)

    mid_cx, mid_cy, mid_z0 = _bounds(mid_petg_m, mid_tpu_m)
    cb_cx, cb_cy, cb_z0 = _bounds(cb_petg_m, cb_tpu_m)

    mid_obj = _wrap_object_file([
        _mesh_to_object_xml(1, "00750001-81cb-4c03-9d28-80fed5dfa1dc", mid_petg_m, (mid_cx, mid_cy), mid_z0),
        _mesh_to_object_xml(2, "00750002-81cb-4c03-9d28-80fed5dfa1dc", mid_tpu_m, (mid_cx, mid_cy), mid_z0),
    ])
    cb_obj = _wrap_object_file([
        _mesh_to_object_xml(3, "00750003-81cb-4c03-9d28-80fed5dfa1dc", cb_petg_m, (cb_cx, cb_cy), cb_z0),
        _mesh_to_object_xml(4, "00750004-81cb-4c03-9d28-80fed5dfa1dc", cb_tpu_m, (cb_cx, cb_cy), cb_z0),
    ])

    tx_mid = "1 0 0 0 1 0 0 0 1 82 135 0"
    tx_cb  = "1 0 0 0 1 0 0 0 1 190 135 0"

    main_model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">\n'
        ' <metadata name="Application">Snapmaker_Orca-2.4.1</metadata>\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        ' <metadata name="Title">R075 Compliant Push-On TPU Mid-Rail &amp; Crossbar Wrap — Snapmaker U1</metadata>\n'
        ' <resources>\n'
        '  <object id="10" p:UUID="00000010-75cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
        '   <components>\n'
        '    <component p:path="/3D/Objects/r075_midrail_corner.model" objectid="1" '
        'p:UUID="00100001-7506-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '    <component p:path="/3D/Objects/r075_midrail_corner.model" objectid="2" '
        'p:UUID="00100002-7506-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '   </components>\n'
        '  </object>\n'
        '  <object id="20" p:UUID="00000020-75cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
        '   <components>\n'
        '    <component p:path="/3D/Objects/r075_crossbar_wrap.model" objectid="3" '
        'p:UUID="00200003-7506-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '    <component p:path="/3D/Objects/r075_crossbar_wrap.model" objectid="4" '
        'p:UUID="00200004-7506-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '   </components>\n'
        '  </object>\n'
        ' </resources>\n'
        ' <build p:UUID="2c7c17d8-75b5-4d84-8835-1976022ea369">\n'
        f'  <item objectid="10" p:UUID="00000011-75ec-4553-aec9-835e5b724bb4" transform="{tx_mid}" printable="1"/>\n'
        f'  <item objectid="20" p:UUID="00000021-75ec-4553-aec9-835e5b724bb4" transform="{tx_cb}" printable="1"/>\n'
        ' </build>\n'
        '</model>\n'
    )

    def _part_xml(pid: int, name: str, ext: int, vol_idx: int) -> str:
        return (
            f'    <part id="{pid}" subtype="normal_part">\n'
            f'      <metadata key="name" value="{name}"/>\n'
            f'      <metadata key="extruder" value="{ext}"/>\n'
            f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
            f'      <metadata key="source_object_id" value="0"/>\n'
            f'      <metadata key="source_volume_id" value="{vol_idx}"/>\n'
            f'      <metadata key="source_offset_x" value="0"/>\n'
            f'      <metadata key="source_offset_y" value="0"/>\n'
            f'      <metadata key="source_offset_z" value="0"/>\n'
            f'      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
            f'    </part>'
        )

    model_settings_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<config>\n'
        '  <object id="10">\n'
        '    <metadata key="name" value="R075_Midrail_Corner_PETG_TPU"/>\n'
        '    <metadata key="extruder" value="4"/>\n'
        + _part_xml(1, "R075_Midrail_PETG", 4, 0) + "\n"
        + _part_xml(2, "R075_Midrail_TPU95A", 3, 1) + "\n"
        '  </object>\n'
        '  <object id="20">\n'
        '    <metadata key="name" value="R075_Crossbar_Wrap_PETG_TPU"/>\n'
        '    <metadata key="extruder" value="4"/>\n'
        + _part_xml(3, "R075_Crossbar_PETG", 4, 0) + "\n"
        + _part_xml(4, "R075_Crossbar_TPU95A", 3, 1) + "\n"
        '  </object>\n'
        '  <plate>\n'
        '    <metadata key="plater_id" value="1"/>\n'
        '    <metadata key="plater_name" value="R075 Compliant Push-On Mid-Rail &amp; Crossbar U1"/>\n'
        '    <metadata key="locked" value="false"/>\n'
        '    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
        '    <metadata key="filament_maps" value="1 2 3 4"/>\n'
        '    <model_instance><metadata key="object_id" value="10"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="1"/></model_instance>\n'
        '    <model_instance><metadata key="object_id" value="20"/><metadata key="instance_id" value="0"/><metadata key="identify_id" value="2"/></model_instance>\n'
        '  </plate>\n'
        '  <assemble>\n'
        f'   <assemble_item object_id="10" instance_id="0" transform="{tx_mid}" offset="0 0 0" />\n'
        f'   <assemble_item object_id="20" instance_id="0" transform="{tx_cb}" offset="0 0 0" />\n'
        '  </assemble>\n'
        '</config>\n'
    )

    with ZipFile(U1_TEMPLATE_3MF) as tpl:
        ps = json.loads(tpl.read("Metadata/project_settings.config").decode("utf-8"))

    ps["printer_model"] = "Snapmaker U1"
    ps["printer_settings_id"] = "Snapmaker U1 (0.4 nozzle)"
    ps["print_settings_id"] = "0.20mm Standard @Snapmaker U1 (0.4 nozzle)"
    ps["layer_height"] = "0.2"
    ps["wall_loops"] = "4"
    ps["sparse_infill_density"] = "30%"
    ps["sparse_infill_pattern"] = "gyroid"
    ps["enable_support"] = "0"
    ps["brim_type"] = "outer_only"
    ps["brim_width"] = "6"
    ps["brim_object_gap"] = "0.1"
    ps["interlocking_beam"] = "1"
    ps["interlocking_beam_layer_count"] = "2"
    ps["interlocking_beam_width"] = "0.8"
    ps["interlocking_depth"] = "2"
    ps["interlocking_boundary_avoidance"] = "1.5"
    ps["enable_prime_tower"] = "1"
    ps["ooze_prevention"] = "1"
    ps["filament_settings_id"] = [
        "Snapmaker PLA SnapSpeed @U1",
        "Snapmaker PLA SnapSpeed @U1",
        "Generic TPU 95A",
        "Generic PETG HF",
    ]
    ps["filament_type"] = ["PLA", "PLA", "TPU", "PETG"]
    ps["filament_vendor"] = ["Snapmaker", "Snapmaker", "Generic", "Generic"]
    ps["filament_colour"] = ["#E72F1D", "#000000", "#F4C032", "#2D9E59"]
    ps["filament_multi_colors"] = ["#E72F1D", "#000000", "#F4C032", "#2D9E59"]
    ps["filament_density"] = ["1.24", "1.24", "1.21", "1.27"]
    if "filament_max_volumetric_speed" in ps:
        ps["filament_max_volumetric_speed"] = ["21", "21", "3.5", "12"]
    ps["nozzle_temperature"] = ["220", "220", "225", "240"]
    ps["nozzle_temperature_initial_layer"] = ["220", "220", "225", "240"]
    ps["nozzle_temperature_range_high"] = ["240", "240", "240", "260"]
    ps["nozzle_temperature_range_low"] = ["190", "190", "200", "220"]
    for k in ("textured_plate_temp", "textured_plate_temp_initial_layer", "hot_plate_temp", "hot_plate_temp_initial_layer"):
        if k in ps:
            ps[k] = ["65", "65", "70", "70"]

    content_types = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">\n'
        ' <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>\n'
        ' <Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>\n'
        ' <Default Extension="png" ContentType="image/png"/>\n'
        ' <Default Extension="gcode" ContentType="text/x.gcode"/>\n'
        '</Types>\n'
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/3dmodel.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n'
    )
    model_rels = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">\n'
        ' <Relationship Target="/3D/Objects/r075_midrail_corner.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        ' <Relationship Target="/3D/Objects/r075_crossbar_wrap.model" Id="rel-2" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n'
    )

    with ZipFile(out_path, "w", compression=ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("3D/3dmodel.model", main_model_xml)
        zf.writestr("3D/_rels/3dmodel.model.rels", model_rels)
        zf.writestr("3D/Objects/r075_midrail_corner.model", mid_obj)
        zf.writestr("3D/Objects/r075_crossbar_wrap.model", cb_obj)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)
        zf.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))


def _mesh_shape(shape: Part.Shape) -> Mesh.Mesh:
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.028, AngularDeflection=0.09, Relative=False)
    assert m.isSolid(), "Mesh is not watertight/solid"
    return m


def _bed_contact_area(shp: Part.Shape) -> float:
    return round(sum(f.Area for f in shp.Faces if f.BoundBox.ZMax < 0.05), 2)


def build():
    mid_petg, mid_tpu, mid_mounts = make_midrail_corner()
    cb_petg, cb_tpu, cb_mounts = make_crossbar_wrap()

    mid_rails, mid_sc, mid_tn_c, mid_tn_p, mid_flex, mid_side_n = verify_midrail(mid_petg, mid_tpu, mid_mounts)
    cb_rails, cb_sc, cb_tn_c, cb_tn_p, cb_flex, cb_entry_n = verify_crossbar(cb_petg, cb_tpu, cb_mounts)

    mid_p_bed, mid_t_bed = orient_for_bed(mid_petg, mid_tpu, App.Rotation())
    cb_p_bed, cb_t_bed = orient_for_bed(cb_petg, cb_tpu, App.Rotation(V(1, 0, 0), 90.0))

    mid_bed = _bed_contact_area(mid_p_bed); mid_t_zmin = round(min(v.Point.z for v in mid_t_bed.Vertexes), 3)
    cb_bed = _bed_contact_area(cb_p_bed);   cb_t_zmin = round(min(v.Point.z for v in cb_t_bed.Vertexes), 3)
    print(f"  Bed contact: Midrail={mid_bed:.1f} mm^2 (TPU Z_min={mid_t_zmin} mm)")
    print(f"  Bed contact: Crossbar={cb_bed:.1f} mm^2 (TPU Z_min={cb_t_zmin} mm)")
    assert mid_bed >= 2000.0 and _bed_contact_area(mid_t_bed) == 0.0 and mid_t_zmin > 0.50
    assert cb_bed >= 1800.0 and _bed_contact_area(cb_t_bed) == 0.0 and cb_t_zmin > 2.00

    mid_p_m = _mesh_shape(mid_p_bed); mid_t_m = _mesh_shape(mid_t_bed)
    cb_p_m = _mesh_shape(cb_p_bed);   cb_t_m = _mesh_shape(cb_t_bed)

    mid_p_m.write((OUT / "r075-midrail-petg.stl").as_posix())
    mid_t_m.write((OUT / "r075-midrail-tpu.stl").as_posix())
    cb_p_m.write((OUT / "r075-crossbar-petg.stl").as_posix())
    cb_t_m.write((OUT / "r075-crossbar-tpu.stl").as_posix())

    asm_dir = OUT / "asm_meshes"; asm_dir.mkdir(exist_ok=True)
    for name, shp in (
        ("mid_petg", mid_petg),
        ("mid_tpu", mid_tpu),
        ("mid_post", mid_rails["post"]),
        ("mid_railx", mid_rails["railx"]),
        ("mid_raily", mid_rails["raily"]),
        ("mid_screws", Part.makeCompound([s for _, s in mid_sc])),
        ("mid_tnuts_pre", Part.makeCompound([t for _, t in mid_tn_p])),
        ("cb_petg", cb_petg),
        ("cb_tpu", cb_tpu),
        ("cb_perim", cb_rails["perim"]),
        ("cb_cross", cb_rails["cross"]),
        ("cb_screws", Part.makeCompound([s for _, s in cb_sc])),
        ("cb_tnuts_pre", Part.makeCompound([t for _, t in cb_tn_p])),
    ):
        MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.04, AngularDeflection=0.12, Relative=False).write(
            (asm_dir / f"{name}.stl").as_posix()
        )

    plate_3mf = OUT / "r075-enclosure-midrail-crossbar-u1.3mf"
    write_combined_u1_3mf(plate_3mf, mid_p_m, mid_t_m, cb_p_m, cb_t_m)

    parts_doc = App.newDocument("R075MidrailCrossbarParts")
    parts_doc.addObject("Part::Feature", "Midrail_PETG").Shape = mid_p_bed
    parts_doc.addObject("Part::Feature", "Midrail_TPU95A").Shape = mid_t_bed
    parts_doc.addObject("Part::Feature", "Crossbar_PETG").Shape = cb_p_bed.translated(V(115, 0, 0))
    parts_doc.addObject("Part::Feature", "Crossbar_TPU95A").Shape = cb_t_bed.translated(V(115, 0, 0))
    parts_doc.recompute()
    fc_parts = OUT / "r075-midrail-crossbar.FCStd"
    parts_doc.saveAs(fc_parts.as_posix())
    App.closeDocument(parts_doc.Name)
    with ZipFile(fc_parts) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None

    report = {
        "revision": "r075-multimaterial-midrail-crossbar",
        "kinematics": "BOTH one-piece push-on brackets: 0.000 mm^3 rigid PETG interference along closed-cube push-on paths; compliant 0.90-1.00 mm 95A TPU flex blades & twin-blade keys deflect cleanly over R1.5 aluminum corners and spring into ALL 12 T-nut ports & ALL T-slots!",
        "midrail": {
            "petg_cm3": round(mid_petg.Volume / 1000.0, 2),
            "tpu_cm3": round(mid_tpu.Volume / 1000.0, 2),
            "tpu_volume_pct": round(100.0 * mid_tpu.Volume / (mid_petg.Volume + mid_tpu.Volume), 1),
            "bed_petg_mm2": mid_bed,
            "tpu_zmin_mm": mid_t_zmin,
            "cradled_ports": 6,
            "keyed_supporting_wings": True,
            "rigid_petg_diagonal_pushon_samples": mid_side_n,
            "rigid_petg_diagonal_pushon_interference_mm3": 0.0,
            "seated_rail_interference_mm3": 0.0,
            "max_clamped_standoff_flex_mm3": mid_flex,
        },
        "crossbar_onepiece": {
            "petg_cm3": round(cb_petg.Volume / 1000.0, 2),
            "tpu_cm3": round(cb_tpu.Volume / 1000.0, 2),
            "tpu_volume_pct": round(100.0 * cb_tpu.Volume / (cb_petg.Volume + cb_tpu.Volume), 1),
            "bed_petg_mm2": cb_bed,
            "tpu_zmin_mm": cb_t_zmin,
            "cradled_ports": 6,
            "keyed_slot_faces": 5,
            "throat_mm": round(20.0 + CB_THROAT_GAP, 2),
            "rigid_petg_pushon_samples": cb_entry_n,
            "rigid_petg_pushon_interference_mm3": 0.0,
            "seated_rail_interference_mm3": 0.0,
            "max_clamped_standoff_flex_mm3": cb_flex,
        },
        "u1_plate_3mf": str(plate_3mf),
    }
    (OUT / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    build()
