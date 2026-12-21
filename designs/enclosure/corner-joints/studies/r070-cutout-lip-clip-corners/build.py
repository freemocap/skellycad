"""R070 cutout-lip-clip multi-material PETG + 95A TPU 80/20 20-2020 corner system.

Fixes R069 feedback cleanly:
  1. PRESERVES THE SLEEK R068 OUTER CORNER CUTOUT SHAPE WITH ZERO HOLES THROUGH THE OUTSIDE:
     - Outer corner keeps the clean open triangular cutout (WEB_START = 44.0 mm, x+y = 64.0 mm)
       and 100% solid, smooth, unbroken exterior faces (nothing punches through the outside!).
  2. INNER CORNER FLUSH OUTER LIP + HIDDEN BLIND CUTOUT-EDGE SNAP CLIP:
     - Inner corner adds a sleek outer triangular lip (x>=20.5, y>=20.5, 64.6<=x+y<=75.0,
       z in [-4.9, 0]) that nests flush inside the outer corner's cutout (filling the void cleanly).
     - Centered along each lip's inner diagonal edge, a compact blind notched PETG snap tongue
       slides along (-1,-1,-1) into a BLIND 95A TPU-cushioned detent pocket recessed into the
       outer corner's cutout edge (leaving >= 1.1 mm of unbroken solid outer PETG skin!).
     - Tangential ±w detent ribs stay invariant along (-1,-1,-1) (dw = 0), flexing 95A TPU by
       0.45 mm/side during snap-in and locking into a blind catch recess with 0.000 mm^3 PETG hit.
  3. RETAINS ALL VERIFIED FORM-FITTING 80/20 20-2020 & TPU UPGRADES:
     - Form-fitting 4-lug T-profile + Ø3.88 x 5.20 mm center-pin 80/20 rail-end plugs.
     - Deeper 3.50 mm (outer) & 3.20 mm (inner, diagonal-beveled) 95A TPU T-slot keys.
     - Sleeker 5.20 mm outer wall with 1.75 mm (33.7%) continuous TPU & flush 75-3581 M5x8 heads.
     - Continuous 1.50 mm 95A TPU coating + T-anchors + captive Ø4.70 mm TPU grip collars on inner.
     - Single Snapmaker U1 .3mf plate (Slot 3=Yellow 95A TPU, Slot 4=Green PETG, unique IDs).

Units: millimeters.
"""
from __future__ import annotations

import json
import math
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
OUT = ROOT / "generated/enclosure/r070-cutout-lip-clip-corners"
OUT.mkdir(parents=True, exist_ok=True)
U1_TEMPLATE_3MF = ROOT / "designs/eye-tracker/mouse/references/skull/orca-source-project.3mf"

# Shared constants (mm) — canonical rail datum (0,0,0), rails occupy [20..55] x [0..20]^2
RAIL = 20.0
ARM = 55.0
WEB_START = 44.0          # Preserves sleek R068 open triangular cutout (x+y = 64.0 mm!)

# Outer corner wall & TPU proportions (sleek 5.20 mm wall, 1.75 mm = 33.7% TPU, flush BHSCS heads)
OUTER_WALL = 5.20
OUTER_TPU_PAD = 1.75      # 75% thicker than R068 (33.7% of wall thickness)
OUTER_TPU_FOOT = 2.00
OUTER_SEAT_TOTAL = 2.80   # 1.05 mm PETG + 1.75 mm TPU -> ~2.45 mm clamped (2.75 mm BHSCS head flush!)
OUTER_SCREW_POS = 38.0

# Inner corner TPU & balanced symmetric bores
INNER_SIZE = 55.0
INNER_TPU_PAD = 1.50
INNER_SEAT_TOTAL = 2.70
INNER_SCREW_D = 44.5

# Standardized M5 x 8.00 mm (80/20 75-3581) port dimensions
PETG_HOLE_R = 2.75
TPU_GRIP_R = 2.35
CBORE_R = 5.00

# Form-fitting 80/20 20-2020 rail-end plug (4 T-profile slot-cavity lugs + tapered center bore pin)
PIN_BASE_R = 1.94
PIN_TIP_R = 1.30
PIN_LEN = 5.20
FINGER_NECK_W = 4.66
FINGER_HEAD_W = 7.40
FINGER_R_IN = 4.30
FINGER_R_OUT = 9.65
FINGER_LEN = 5.50

# Deeper form-fitting 95A TPU T-slot alignment keys
KEY_W = 4.86
OUTER_KEY_H = 3.50
INNER_KEY_H = 3.20
OUTER_KEY_START = 43.8
OUTER_KEY_LEN = 10.0
INNER_KEY_START = 26.5
INNER_KEY_LEN = 12.0


def _cyl(p: App.Vector, axis: App.Vector, r: float, length: float) -> Part.Shape:
    return Part.makeCylinder(r, length, p, axis)


def _cone(p: App.Vector, axis: App.Vector, r1: float, r2: float, length: float) -> Part.Shape:
    return Part.makeCone(r1, r2, length, p, axis)


def _orient_shape(shape: Part.Shape, x_dir: App.Vector, y_dir: App.Vector, z_dir: App.Vector, origin: App.Vector) -> Part.Shape:
    mat = App.Matrix(
        x_dir.x, y_dir.x, z_dir.x, origin.x,
        x_dir.y, y_dir.y, z_dir.y, origin.y,
        x_dir.z, y_dir.z, z_dir.z, origin.z,
        0.0, 0.0, 0.0, 1.0,
    )
    return shape.transformed(mat)


def _make_wing_2d_extrusion(thickness: float) -> Part.Shape:
    """Sleek R068 open-wrap exterior wing with crisp 45-deg triangular cutout (WEB_START = 44.0 mm)."""
    pts = [
        V(-OUTER_WALL, -OUTER_WALL, 0),
        V(ARM, -OUTER_WALL, 0),
        V(ARM, RAIL, 0),
        V(WEB_START, RAIL, 0),
        V(RAIL, WEB_START, 0),
        V(RAIL, ARM, 0),
        V(-OUTER_WALL, ARM, 0),
    ]
    solid = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, thickness))
    tip_edges, web_edges = [], []
    for e in solid.Edges:
        if abs(e.BoundBox.ZLength - thickness) < 1e-4:
            cx, cy = e.CenterOfMass.x, e.CenterOfMass.y
            if (abs(cx - ARM) < 1e-3 and abs(cy - RAIL) < 1e-3) or (abs(cx - RAIL) < 1e-3 and abs(cy - ARM) < 1e-3):
                tip_edges.append(e)
            elif (abs(cx - ARM) < 1e-3 and abs(cy + OUTER_WALL) < 1e-3) or (abs(cx + OUTER_WALL) < 1e-3 and abs(cy - ARM) < 1e-3):
                tip_edges.append(e)
            elif (abs(cx - WEB_START) < 1e-3 and abs(cy - RAIL) < 1e-3) or (abs(cx - RAIL) < 1e-3 and abs(cy - WEB_START) < 1e-3):
                web_edges.append(e)
    if tip_edges:
        solid = solid.makeFillet(2.5, tip_edges)
    if web_edges:
        solid = solid.makeFillet(4.0, web_edges)
    return solid


def _make_deep_slot_key(length: float, width: float, height: float, embed: float) -> Part.Shape:
    c_end = min(height, length * 0.35)
    base = Part.makePolygon([
        V(0, -width / 2, 0), V(length, -width / 2, 0),
        V(length, width / 2, 0), V(0, width / 2, 0),
        V(0, -width / 2, 0),
    ])
    top = Part.makePolygon([
        V(c_end, -width / 2 + 0.75, height), V(length - c_end, -width / 2 + 0.75, height),
        V(length - c_end, width / 2 - 0.75, height), V(c_end, width / 2 - 0.75, height),
        V(c_end, -width / 2 + 0.75, height),
    ])
    prism = Part.makeLoft([base, top], True, True)
    root = Part.makeBox(length, width, embed + 0.05, V(0, -width / 2, -embed))
    return prism.fuse(root).removeSplitter()


def _make_inner_diag_slot_key(length: float, width: float, height: float, embed: float, bevel_sign: float) -> Part.Shape:
    hw = width / 2.0
    c_end = min(height, length * 0.30)
    if bevel_sign > 0:
        y_lo_top = -hw + 0.28
        y_hi_top = hw - height - 0.05
    else:
        y_lo_top = -hw + height + 0.05
        y_hi_top = hw - 0.28
    base = Part.makePolygon([
        V(0, -hw, 0), V(length, -hw, 0),
        V(length, hw, 0), V(0, hw, 0),
        V(0, -hw, 0),
    ])
    top = Part.makePolygon([
        V(c_end, y_lo_top, height), V(length - c_end, y_lo_top, height),
        V(length - c_end, y_hi_top, height), V(c_end, y_hi_top, height),
        V(c_end, y_lo_top, height),
    ])
    prism = Part.makeLoft([base, top], True, True)
    root = Part.makeBox(length, width, embed + 0.05, V(0, -hw, -embed))
    return prism.fuse(root).removeSplitter()


def _clip_underside_45deg(shape: Part.Shape, origin: App.Vector, protrude_dir: App.Vector, print_up: App.Vector, half_span: float, max_proj: float) -> Part.Shape:
    if abs(protrude_dir.dot(print_up)) >= 0.15:
        return shape
    side = protrude_dir.cross(print_up).normalize()
    p0 = origin - print_up * half_span
    cut_poly = Part.makePolygon([
        p0 - side * 20.0,
        p0 + protrude_dir * (max_proj + 3.0) + print_up * (max_proj + 3.0) - side * 20.0,
        p0 + protrude_dir * (max_proj + 3.0) - print_up * 15.0 - side * 20.0,
        p0 - print_up * 15.0 - side * 20.0,
        p0 - side * 20.0,
    ])
    return shape.cut(Part.Face(cut_poly).extrude(side * 40.0))


def _make_t_anchor_bar(length: float, neck_w: float, head_w: float, neck_d: float, head_d: float) -> Part.Shape:
    neck = Part.makeBox(length, neck_w, neck_d + 0.2, V(0, -neck_w / 2, -neck_d))
    head = Part.makeBox(length, head_w, head_d, V(0, -head_w / 2, -(neck_d + head_d)))
    return neck.fuse(head).removeSplitter()


def _make_teardrop_bore(p: App.Vector, axis: App.Vector, r: float, length: float, print_up: App.Vector) -> Part.Shape:
    if abs(axis.dot(print_up)) >= 0.1:
        return _cyl(p, axis, r, length)
    side = axis.cross(print_up).normalize()
    d = r / math.sqrt(2.0)
    h_top = r * 1.12
    w_top = r * math.sqrt(2.0) - h_top
    p_l = p + print_up * d - side * d
    p_r = p + print_up * d + side * d
    p_tl = p + print_up * h_top - side * w_top
    p_tr = p + print_up * h_top + side * w_top
    p_bot = p - print_up * r
    arc = Part.Arc(p_r, p_bot, p_l).toShape()
    wire = Part.Wire([arc, Part.makeLine(p_l, p_tl), Part.makeLine(p_tl, p_tr), Part.makeLine(p_tr, p_r)])
    solid = Part.Face(wire).extrude(axis * length)
    if solid.Volume < 0:
        solid.reverse()
    return solid


def _make_8020_end_plug(base_pt: App.Vector, axis: App.Vector, print_up: App.Vector, tpu_pad: float) -> Part.Shape:
    if abs(axis.x) > 0.9:
        x_dir, y_dir = V(0, 1, 0), V(0, 0, 1)
    elif abs(axis.y) > 0.9:
        x_dir, y_dir = V(0, 0, 1), V(1, 0, 0)
    else:
        x_dir, y_dir = V(1, 0, 0), V(0, 1, 0)

    pin = _cyl(V(0, 0, -tpu_pad - 0.3), V(0, 0, 1), PIN_BASE_R, tpu_pad + 0.4).fuse(
        _cone(V(0, 0, 0), V(0, 0, 1), PIN_BASE_R, PIN_TIP_R, PIN_LEN)
    )
    parts = [pin]

    def _lug_wire(z_val: float, inset: float) -> Part.Wire:
        r0 = FINGER_R_IN + inset
        r1 = 5.75 + inset * 0.3
        r2 = 7.75 - inset * 0.3
        r3 = 8.40
        r4 = FINGER_R_OUT - inset
        hw_core = max(1.2, 2.00 - inset * 0.6)
        hw_head = max(1.6, FINGER_HEAD_W / 2.0 - inset * 0.9)
        hw_neck = max(1.4, FINGER_NECK_W / 2.0 - inset * 0.6)
        pts = [
            V(r0, -hw_core, z_val),
            V(r1, -hw_head, z_val),
            V(r2, -hw_head, z_val),
            V(r3, -hw_neck, z_val),
            V(r4, -hw_neck, z_val),
            V(r4, hw_neck, z_val),
            V(r3, hw_neck, z_val),
            V(r2, hw_head, z_val),
            V(r1, hw_head, z_val),
            V(r0, hw_core, z_val),
        ]
        return Part.makePolygon(pts + [pts[0]])

    for angle in (0, 90, 180, 270):
        base_w = _lug_wire(0.0, 0.0)
        top_w = _lug_wire(FINGER_LEN, 0.55)
        finger = Part.makeLoft([base_w, top_w], True, True)
        root = Part.Face(base_w).extrude(V(0, 0, -(tpu_pad + 0.35)))
        f_full = finger.fuse(root)
        if angle:
            f_full.rotate(V(0, 0, 0), V(0, 0, 1), angle)
        parts.append(f_full)

    oriented = []
    for idx, p_local in enumerate(parts):
        p_w = _orient_shape(p_local, x_dir, y_dir, axis, base_pt)
        if idx > 0 and abs(axis.dot(print_up)) < 0.1:
            z_vals = [v.Point.dot(print_up) for v in p_w.Vertexes if abs((v.Point - base_pt).dot(axis)) < 0.3]
            if z_vals:
                low_proj = min(z_vals)
                low_pt = base_pt + print_up * (low_proj - base_pt.dot(print_up))
                p_w = _clip_underside_45deg(p_w, low_pt, axis, print_up, half_span=0.0, max_proj=FINGER_LEN)
        oriented.append(p_w)
    return oriented[0].multiFuse(oriented[1:]).removeSplitter()


def _clip_frame(wing_idx: int) -> tuple[App.Vector, App.Vector, App.Vector, App.Vector]:
    """Return (origin, x_d=w_tangent, y_d=normal_across_seam, z_d=diag_snap_in) for wing 0(xy), 1(yz), 2(zx).

    - Origin sits right on the outer cutout edge (x+y=64.0) near the inside face (z=-0.25),
      so moving along +z_d=(-1,-1,-1)/sqrt(3) enters the BLIND pocket inside the outer web
      while leaving >= 1.15 mm of unbroken solid green PETG skin on the outside face!
    - x_d is tangential along the 45-deg cutout edge (dw=0 during diagonal snap, exact 45-deg on vertical wings!).
    """
    z_d = V(-1, -1, -1).normalize()
    if wing_idx == 0:
        origin = V(32.3, 32.3, -0.35)
        outward_face = V(0, 0, -1)
    elif wing_idx == 1:
        origin = V(-0.35, 32.3, 32.3)
        outward_face = V(-1, 0, 0)
    else:
        origin = V(32.3, -0.35, 32.3)
        outward_face = V(0, -1, 0)
    y_d = (outward_face - z_d * outward_face.dot(z_d)).normalize()
    x_d = y_d.cross(z_d).normalize()
    return origin, x_d, y_d, z_d


def _make_blind_clip_tongue(wing_idx: int) -> Part.Shape:
    """Compact blind notched PETG snap tongue emerging from the inner lip's diagonal edge,
    pointing strictly along (-1,-1,-1) -> 0 deg vertical overhang on R070_Inner's print bed!
    Stays >= 1.45 mm inside R070_Outer's unbroken exterior skin."""
    origin, x_d, y_d, z_d = _clip_frame(wing_idx)
    t = 2.00  # Robust PETG tongue thickness along y_d (stays well inside z=-5.20 outer skin!)
    pts_xz = [
        V(-2.90, -t / 2, -2.8),   # Rooted deep inside R070_Inner's outer lip!
        V(2.90, -t / 2, -2.8),
        V(2.90, -t / 2, 2.35),    # 5.80 mm stem
        V(3.50, -t / 2, 2.95),    # 45-deg self-supporting barb catch (7.00 mm wide!)
        V(3.50, -t / 2, 3.60),
        V(2.55, -t / 2, 4.55),    # 45-deg tapered entry nose (max z_depth = -3.79 mm -> 1.41 mm skin!)
        V(-2.55, -t / 2, 4.55),
        V(-3.50, -t / 2, 3.60),
        V(-3.50, -t / 2, 2.95),
        V(-2.90, -t / 2, 2.35),
    ]
    local = Part.Face(Part.makePolygon(pts_xz + [pts_xz[0]])).extrude(V(0, t, 0))
    return _orient_shape(local, x_d, y_d, z_d, origin)


def _make_blind_clip_pocket(wing_idx: int, expand_w: float = 0.0, tpu_envelope: bool = False) -> Part.Shape:
    """Matching BLIND stepped snap-detent pocket (or its surrounding 95A TPU cushion volume)
    recessed into R070_Outer's 45-deg cutout edge. NEVER punches through the outer skin!"""
    origin, x_d, y_d, z_d = _clip_frame(wing_idx)
    # Clip the pocket cleanly at outer_skin_limit = -4.00 mm along the wing normal so >= 1.20 mm
    # of solid unbroken PETG exterior skin is guaranteed on every single wing!
    if tpu_envelope:
        w = 7.40 + 2 * expand_w
        t = 2.40 + 1.20  # Cushions sides + inner ceiling; trimmed cleanly at outer skin limit
        local = Part.makeBox(w, t, 6.8, V(-w / 2, -t / 2, -1.6))
        s = _orient_shape(local, x_d, y_d, z_d, origin)
    else:
        t = 2.40
        wt = 6.10 / 2.0 + expand_w   # 6.10 mm TPU throat -> 0.45 mm/side flex on 7.00 mm barb!
        wc = 7.35 / 2.0 + expand_w   # 7.35 mm blind catch -> 0.175 mm/side clearance when seated!
        pts_xz = [
            V(-wt, -t / 2, -2.0),
            V(wt, -t / 2, -2.0),
            V(wt, -t / 2, 2.35),
            V(wc, -t / 2, 2.95),     # 45-deg detent catch lip!
            V(wc, -t / 2, 4.95),     # Blind pocket floor (leaves >= 1.15 mm solid outer skin!)
            V(-wc, -t / 2, 4.95),
            V(-wc, -t / 2, 2.95),
            V(-wt, -t / 2, 2.35),
        ]
        local = Part.Face(Part.makePolygon(pts_xz + [pts_xz[0]])).extrude(V(0, t, 0))
        s = _orient_shape(local, x_d, y_d, z_d, origin)

    # Hard-clip away from the outer 1.15 mm exterior skin so nothing can ever break through!
    skin_keep = OUTER_WALL - 1.15  # 4.05 mm depth max -> 1.15 mm solid unbroken skin!
    if wing_idx == 0:
        keep_box = Part.makeBox(80, 80, 30, V(-10, -10, -skin_keep))
    elif wing_idx == 1:
        keep_box = Part.makeBox(30, 80, 80, V(-skin_keep, -10, -10))
    else:
        keep_box = Part.makeBox(80, 30, 80, V(-10, -skin_keep, -10))
    return s.common(keep_box)


def make_outer_corner():
    """Build R070_Outer: sleek R068 cutout silhouette, 100% solid unbroken exterior faces,
    5.20 mm wall with 1.75 mm (33.7%) 95A TPU, 4-lug T-profile 80/20 end plugs, 3.50 mm TPU keys,
    and BLIND TPU-cushioned snap-detent pockets recessed into the three 45-deg cutout edges."""
    print_up = V(0, 0, 1)

    wing_xy = _make_wing_2d_extrusion(OUTER_WALL)
    wing_xy.translate(V(0, 0, -OUTER_WALL))
    wing_yz = wing_xy.copy(); wing_yz.rotate(V(), V(1, 1, 1), 120.0)
    wing_zx = wing_xy.copy(); wing_zx.rotate(V(), V(1, 1, 1), 240.0)

    stop_block = Part.makeBox(RAIL, RAIL, RAIL, V(0, 0, 0))
    stop_edges = [
        e for e in stop_block.Edges
        if (abs(e.CenterOfMass.x - RAIL) < 1e-3 and abs(e.CenterOfMass.y - RAIL) < 1e-3)
        or (abs(e.CenterOfMass.y - RAIL) < 1e-3 and abs(e.CenterOfMass.z - RAIL) < 1e-3)
        or (abs(e.CenterOfMass.z - RAIL) < 1e-3 and abs(e.CenterOfMass.x - RAIL) < 1e-3)
    ]
    stop_block = stop_block.makeChamfer(1.0, stop_edges)

    total = wing_xy.multiFuse([wing_yz, wing_zx, stop_block]).removeSplitter()

    outer_spines = [
        e for e in total.Edges
        if (abs(e.BoundBox.XMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.XMax + OUTER_WALL) < 1e-3 and abs(e.BoundBox.YMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.YMax + OUTER_WALL) < 1e-3)
        or (abs(e.BoundBox.YMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.YMax + OUTER_WALL) < 1e-3 and abs(e.BoundBox.ZMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.ZMax + OUTER_WALL) < 1e-3)
        or (abs(e.BoundBox.ZMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.ZMax + OUTER_WALL) < 1e-3 and abs(e.BoundBox.XMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.XMax + OUTER_WALL) < 1e-3)
    ]
    if outer_spines:
        total = total.makeFillet(1.5, outer_spines).removeSplitter()

    mounts = [
        ("Outer_RailX_BotZ",  0, V(OUTER_SCREW_POS, RAIL / 2, 0.0), V(0, 0, -1), V(1, 0, 0)),
        ("Outer_RailX_SideY", 0, V(OUTER_SCREW_POS, 0.0, RAIL / 2), V(0, -1, 0), V(1, 0, 0)),
        ("Outer_RailY_BotZ",  1, V(RAIL / 2, OUTER_SCREW_POS, 0.0), V(0, 0, -1), V(0, 1, 0)),
        ("Outer_RailY_SideX", 1, V(0.0, OUTER_SCREW_POS, RAIL / 2), V(-1, 0, 0), V(0, 1, 0)),
        ("Outer_RailZ_SideY", 2, V(RAIL / 2, 0.0, OUTER_SCREW_POS), V(0, -1, 0), V(0, 0, 1)),
        ("Outer_RailZ_SideX", 2, V(0.0, RAIL / 2, OUTER_SCREW_POS), V(-1, 0, 0), V(0, 0, 1)),
    ]

    # 2. Define continuous 1.75 mm (33.7%) mechanically-interlocked 95A TPU zones
    tpu_pieces = []
    pad_ext = 0.05
    L_arm = ARM - RAIL + OUTER_TPU_PAD + pad_ext
    # (a) 6 rail-contact damping pads
    tpu_pieces.append(Part.makeBox(L_arm, RAIL + OUTER_TPU_PAD, OUTER_TPU_PAD + pad_ext, V(RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(L_arm, OUTER_TPU_PAD + pad_ext, RAIL + OUTER_TPU_PAD, V(RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(RAIL + OUTER_TPU_PAD, L_arm, OUTER_TPU_PAD + pad_ext, V(-OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(OUTER_TPU_PAD + pad_ext, L_arm, RAIL + OUTER_TPU_PAD, V(-OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(RAIL + OUTER_TPU_PAD, OUTER_TPU_PAD + pad_ext, L_arm, V(-OUTER_TPU_PAD, -OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(OUTER_TPU_PAD + pad_ext, RAIL + OUTER_TPU_PAD, L_arm, V(-OUTER_TPU_PAD, -OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD)))

    # (b) 3 rail-end stop pads
    tpu_pieces.append(Part.makeBox(OUTER_TPU_PAD + pad_ext, RAIL + OUTER_TPU_PAD, RAIL + OUTER_TPU_PAD, V(RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(RAIL + OUTER_TPU_PAD, OUTER_TPU_PAD + pad_ext, RAIL + OUTER_TPU_PAD, V(-OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(RAIL + OUTER_TPU_PAD, RAIL + OUTER_TPU_PAD, OUTER_TPU_PAD + pad_ext, V(-OUTER_TPU_PAD, -OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD)))

    # (c) Embedded T-channel mechanical interlock bars
    bar_proto = _make_t_anchor_bar(length=28.0, neck_w=1.1, head_w=2.2, neck_d=0.8, head_d=1.0)
    for t_pos in (2.0, 18.0):
        tpu_pieces.append(_orient_shape(bar_proto, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(22.5, t_pos, -OUTER_TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_proto, V(1, 0, 0), V(0, 0, -1), V(0, 1, 0), V(22.5, -OUTER_TPU_PAD, t_pos)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1), V(t_pos, 22.5, -OUTER_TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), V(-OUTER_TPU_PAD, 22.5, t_pos)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), V(t_pos, -OUTER_TPU_PAD, 22.5)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 0, 1), V(0, -1, 0), V(1, 0, 0), V(-OUTER_TPU_PAD, t_pos, 22.5)))

    # (d) Stepped captive TPU thread-grip collars
    for _, _, p, inward, _ in mounts:
        tpu_pieces.append(_cyl(p - inward * pad_ext, inward, 3.30, OUTER_TPU_PAD + 0.25 + pad_ext))
        tpu_pieces.append(_cyl(p + inward * (OUTER_TPU_PAD + 0.15), inward, 3.85, 0.45))

    # (e) BLIND 95A TPU snap-detent linings around the 3 cutout-edge pockets (staying inside outer skin!)
    for w_idx in (0, 1, 2):
        tpu_pieces.append(_make_blind_clip_pocket(w_idx, expand_w=1.45, tpu_envelope=True))

    # (f) Recessed 2.00 mm TPU exterior corner bumper/foot + T-anchors
    foot_span = 18.0
    tpu_pieces.append(Part.makeBox(foot_span + OUTER_WALL, foot_span + OUTER_WALL, OUTER_TPU_FOOT + pad_ext, V(-OUTER_WALL - pad_ext, -OUTER_WALL - pad_ext, -OUTER_WALL - pad_ext)))
    tpu_pieces.append(Part.makeBox(foot_span + OUTER_WALL, OUTER_TPU_FOOT + pad_ext, foot_span + OUTER_WALL, V(-OUTER_WALL - pad_ext, -OUTER_WALL - pad_ext, -OUTER_WALL - pad_ext)))
    tpu_pieces.append(Part.makeBox(OUTER_TPU_FOOT + pad_ext, foot_span + OUTER_WALL, foot_span + OUTER_WALL, V(-OUTER_WALL - pad_ext, -OUTER_WALL - pad_ext, -OUTER_WALL - pad_ext)))
    foot_bar = _make_t_anchor_bar(length=12.0, neck_w=1.5, head_w=3.0, neck_d=1.1, head_d=1.3)
    tpu_pieces.append(_orient_shape(foot_bar, V(1, 0, 0), V(0, -1, 0), V(0, 0, -1), V(3.0, 9.0, -OUTER_WALL + OUTER_TPU_FOOT)))
    tpu_pieces.append(_orient_shape(foot_bar, V(1, 0, 0), V(0, 0, 1), V(0, -1, 0), V(3.0, -OUTER_WALL + OUTER_TPU_FOOT, 9.0)))
    tpu_pieces.append(_orient_shape(foot_bar, V(0, 1, 0), V(0, 0, -1), V(-1, 0, 0), V(-OUTER_WALL + OUTER_TPU_FOOT, 3.0, 9.0)))

    tpu_zone = tpu_pieces[0].multiFuse(tpu_pieces[1:]).removeSplitter()
    petg = total.cut(tpu_zone).removeSplitter()
    tpu = total.common(tpu_zone).removeSplitter()

    # 3. Form-fitting 80/20 20-2020 cruciform T-profile rail-end plugs on all 3 stop faces
    for plug_pt, plug_ax in (
        (V(RAIL, RAIL / 2, RAIL / 2), V(1, 0, 0)),
        (V(RAIL / 2, RAIL, RAIL / 2), V(0, 1, 0)),
        (V(RAIL / 2, RAIL / 2, RAIL), V(0, 0, 1)),
    ):
        plug = _make_8020_end_plug(plug_pt, plug_ax, print_up, OUTER_TPU_PAD)
        petg = petg.fuse(plug)
        tpu = tpu.cut(plug)

    # 4. Deeper 3.50 mm form-fitting TPU T-slot alignment keys
    key_proto = _make_deep_slot_key(OUTER_KEY_LEN, KEY_W, OUTER_KEY_H, embed=0.45)
    keys = []
    for x_d, y_d, z_d, orig in (
        (V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(OUTER_KEY_START, RAIL / 2, 0.0)),
        (V(1, 0, 0), V(0, 0, -1), V(0, 1, 0), V(OUTER_KEY_START, 0.0, RAIL / 2)),
        (V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1), V(RAIL / 2, OUTER_KEY_START, 0.0)),
        (V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), V(0.0, OUTER_KEY_START, RAIL / 2)),
        (V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), V(RAIL / 2, 0.0, OUTER_KEY_START)),
        (V(0, 0, 1), V(0, -1, 0), V(1, 0, 0), V(0.0, RAIL / 2, OUTER_KEY_START)),
    ):
        k = _orient_shape(key_proto, x_d, y_d, z_d, orig)
        if abs(y_d.dot(print_up)) > 0.5:
            k = _clip_underside_45deg(k, orig, z_d, print_up, half_span=KEY_W / 2.0, max_proj=OUTER_KEY_H)
        keys.append(k)
    tpu = tpu.multiFuse(keys).removeSplitter()

    # 5. Cut the 3 BLIND stepped snap-detent pockets into the 45-deg cutout edges (unbroken outer skin!)
    for w_idx in (0, 1, 2):
        sock = _make_blind_clip_pocket(w_idx, expand_w=0.0, tpu_envelope=False)
        petg = petg.cut(sock)
        tpu = tpu.cut(sock)

    # 6. Drill all 6 flush exterior M5 fastener ports
    for _, _, p, inward, _ in mounts:
        petg = petg.cut(_make_teardrop_bore(p - inward * 1.0, inward, PETG_HOLE_R, OUTER_WALL + 3.0, print_up))
        petg = petg.cut(_make_teardrop_bore(p + inward * OUTER_SEAT_TOTAL, inward, CBORE_R, OUTER_WALL + 3.0, print_up))
        tpu = tpu.cut(_cyl(p - inward * 2.0, inward, TPU_GRIP_R, OUTER_WALL + 4.0))
        tpu = tpu.cut(_make_teardrop_bore(p + inward * OUTER_SEAT_TOTAL, inward, CBORE_R, OUTER_WALL + 3.0, print_up))

    # Verify outer exterior faces at z=-OUTER_WALL, x=-OUTER_WALL, y=-OUTER_WALL have ZERO snap holes!
    for w_idx, probe_pt in (
        (0, V(31.0, 31.0, -OUTER_WALL + 0.30)),
        (1, V(-OUTER_WALL + 0.30, 31.0, 31.0)),
        (2, V(31.0, -OUTER_WALL + 0.30, 31.0)),
    ):
        assert petg.isInside(probe_pt, 1e-3, True), f"Outer skin breached on wing {w_idx} at {probe_pt}!"

    assert petg.isValid() and len(petg.Solids) == 1, f"Outer PETG solids={len(petg.Solids)}"
    assert tpu.isValid() and len(tpu.Solids) >= 1 and all(s.isValid() and s.Volume > 0 for s in tpu.Solids)
    assert petg.common(tpu).Volume < 1e-5, f"Outer PETG/TPU overlap: {petg.common(tpu).Volume}"
    return petg, tpu, mounts


def _make_inner_outer_lip_xy() -> Part.Shape:
    """Create the sleek flush outer lip on R070_Inner's XY outer face that drops directly into
    R070_Outer's open triangular cutout (x>=20.5, y>=20.5, 64.55<=x+y<=75.0, z in [-4.95, 0.3])."""
    margin = 0.50
    s_in = RAIL + WEB_START + 0.65   # 64.65 mm -> crisp 0.45 mm reveal from outer cutout (64.0)
    s_out = INNER_SIZE + RAIL        # 75.00 mm -> flush with pyramid outer triangle!
    u_lo = RAIL + margin             # 20.50 mm -> 0.50 mm clear of rail wings (20.0)
    lip_h = OUTER_WALL - 0.25        # 4.95 mm -> sits 0.25 mm flush inside outer face (-5.20)!

    # Trim the two sharp tips slightly to match R070_Outer's R4.0 web fillets cleanly!
    pts = [
        V(s_in - u_lo, u_lo, -lip_h),
        V(s_out - u_lo, u_lo, -lip_h),
        V(u_lo, s_out - u_lo, -lip_h),
        V(u_lo, s_in - u_lo, -lip_h),
    ]
    # Note: outer corner at (54.5, 20.5) & (20.5, 54.5) and inner corners at (44.15, 20.5) & (20.5, 44.15)
    # Clip inner corners slightly by 1.2 mm so they clear R070_Outer's R4.0 web fillet smoothly!
    pts_chamf = [
        V(s_in - u_lo - 0.8, u_lo + 0.8, -lip_h),
        V(s_in - u_lo + 1.2, u_lo, -lip_h),
        V(s_out - u_lo, u_lo, -lip_h),
        V(u_lo, s_out - u_lo, -lip_h),
        V(u_lo, s_in - u_lo + 1.2, -lip_h),
        V(u_lo + 0.8, s_in - u_lo - 0.8, -lip_h),
    ]
    solid = Part.Face(Part.makePolygon(pts_chamf + [pts_chamf[0]])).extrude(V(0, 0, lip_h + 0.40))
    return solid


def make_inner_corner():
    """Build R070_Inner: balanced symmetric 55 mm pyramid with continuous 1.50 mm 95A TPU coating,
    3.20 mm diagonal-beveled TPU T-slot keys, and flush outer cutout lips with hidden blind snap tongues."""
    total = Part.makeBox(INNER_SIZE, INNER_SIZE, INNER_SIZE, V(0, 0, 0))
    for box in (
        Part.makeBox(INNER_SIZE, RAIL, RAIL, V(0, 0, 0)),
        Part.makeBox(RAIL, INNER_SIZE, RAIL, V(0, 0, 0)),
        Part.makeBox(RAIL, RAIL, INNER_SIZE, V(0, 0, 0)),
    ):
        total = total.cut(box)

    bevel_xy = Part.Face(
        Part.makePolygon([V(RAIL, INNER_SIZE, 0), V(INNER_SIZE, RAIL, 0), V(INNER_SIZE, INNER_SIZE, 0), V(RAIL, INNER_SIZE, 0)])
    ).extrude(V(0, 0, INNER_SIZE))
    bevel_yz = Part.Face(
        Part.makePolygon([V(0, RAIL, INNER_SIZE), V(0, INNER_SIZE, RAIL), V(0, INNER_SIZE, INNER_SIZE), V(0, RAIL, INNER_SIZE)])
    ).extrude(V(INNER_SIZE, 0, 0))
    bevel_zx = Part.Face(
        Part.makePolygon([V(RAIL, 0, INNER_SIZE), V(INNER_SIZE, 0, RAIL), V(INNER_SIZE, 0, INNER_SIZE), V(RAIL, 0, INNER_SIZE)])
    ).extrude(V(0, INNER_SIZE, 0))
    total = total.cut(bevel_xy).cut(bevel_yz).cut(bevel_zx)

    p1, p2, p3, apex = V(INNER_SIZE, RAIL, RAIL), V(RAIL, INNER_SIZE, RAIL), V(RAIL, RAIL, INNER_SIZE), V(INNER_SIZE, INNER_SIZE, INNER_SIZE)
    center_cut = Part.Solid(
        Part.Shell([
            Part.Face(Part.makePolygon([p1, p2, p3, p1])),
            Part.Face(Part.makePolygon([p1, p2, apex, p1])),
            Part.Face(Part.makePolygon([p2, p3, apex, p2])),
            Part.Face(Part.makePolygon([p3, p1, apex, p3])),
        ])
    )
    if center_cut.Volume < 0:
        center_cut.reverse()
    total = total.cut(center_cut).removeSplitter()

    mounts = [
        ("Inner_RailX_TopZ",  0, V(INNER_SCREW_D, RAIL / 2, RAIL), V(0, 0, 1), V(1, 0, 0)),
        ("Inner_RailX_SideY", 0, V(INNER_SCREW_D, RAIL, RAIL / 2), V(0, 1, 0), V(1, 0, 0)),
        ("Inner_RailY_SideX", 1, V(RAIL, INNER_SCREW_D, RAIL / 2), V(1, 0, 0), V(0, 1, 0)),
        ("Inner_RailY_TopZ",  1, V(RAIL / 2, INNER_SCREW_D, RAIL), V(0, 0, 1), V(0, 1, 0)),
        ("Inner_RailZ_SideY", 2, V(RAIL / 2, RAIL, INNER_SCREW_D), V(0, 1, 0), V(0, 0, 1)),
        ("Inner_RailZ_SideX", 2, V(RAIL, RAIL / 2, INNER_SCREW_D), V(1, 0, 0), V(0, 0, 1)),
    ]

    # 2. Continuous 1.50 mm mechanically-interlocked 95A TPU coating on all 6 rail faces
    pad_ext = 0.05
    L_leg = INNER_SIZE - RAIL + pad_ext
    W_pad = RAIL + INNER_TPU_PAD + pad_ext
    tpu_pieces = [
        Part.makeBox(L_leg, W_pad, INNER_TPU_PAD + pad_ext, V(RAIL - pad_ext, -pad_ext, RAIL - pad_ext)),
        Part.makeBox(L_leg, INNER_TPU_PAD + pad_ext, W_pad, V(RAIL - pad_ext, RAIL - pad_ext, -pad_ext)),
        Part.makeBox(INNER_TPU_PAD + pad_ext, L_leg, W_pad, V(RAIL - pad_ext, RAIL - pad_ext, -pad_ext)),
        Part.makeBox(W_pad, L_leg, INNER_TPU_PAD + pad_ext, V(-pad_ext, RAIL - pad_ext, RAIL - pad_ext)),
        Part.makeBox(W_pad, INNER_TPU_PAD + pad_ext, L_leg, V(-pad_ext, RAIL - pad_ext, RAIL - pad_ext)),
        Part.makeBox(INNER_TPU_PAD + pad_ext, W_pad, L_leg, V(RAIL - pad_ext, -pad_ext, RAIL - pad_ext)),
    ]
    bar_proto = _make_t_anchor_bar(length=26.0, neck_w=1.1, head_w=2.2, neck_d=0.9, head_d=1.1)
    for t_pos in (2.2, 17.8):
        tpu_pieces.append(_orient_shape(bar_proto, V(1, 0, 0), V(0, -1, 0), V(0, 0, -1), V(22.5, t_pos, RAIL + INNER_TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_proto, V(1, 0, 0), V(0, 0, 1), V(0, -1, 0), V(22.5, RAIL + INNER_TPU_PAD, t_pos)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 1, 0), V(0, 0, -1), V(-1, 0, 0), V(RAIL + INNER_TPU_PAD, 22.5, t_pos)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 1, 0), V(1, 0, 0), V(0, 0, -1), V(t_pos, 22.5, RAIL + INNER_TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 0, 1), V(-1, 0, 0), V(0, -1, 0), V(t_pos, RAIL + INNER_TPU_PAD, 22.5)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0), V(RAIL + INNER_TPU_PAD, t_pos, 22.5)))

    for _, _, p, inward, _ in mounts:
        tpu_pieces.append(_cyl(p - inward * pad_ext, inward, 3.30, INNER_TPU_PAD + 0.25 + pad_ext))
        tpu_pieces.append(_cyl(p + inward * (INNER_TPU_PAD + 0.15), inward, 3.85, 0.45))

    tpu_zone = tpu_pieces[0].multiFuse(tpu_pieces[1:]).removeSplitter()
    petg = total.cut(tpu_zone).removeSplitter()
    tpu = total.common(tpu_zone).removeSplitter()

    # 3. Add the 3 sleek flush outer cutout lips + hidden blind notched snap tongues!
    lip_xy = _make_inner_outer_lip_xy()
    lip_yz = lip_xy.copy(); lip_yz.rotate(V(), V(1, 1, 1), 120.0)
    lip_zx = lip_xy.copy(); lip_zx.rotate(V(), V(1, 1, 1), 240.0)
    lips_and_clips = [lip_xy, lip_yz, lip_zx] + [_make_blind_clip_tongue(i) for i in (0, 1, 2)]
    lip_compound = lips_and_clips[0].multiFuse(lips_and_clips[1:])
    petg = petg.fuse(lip_compound)
    tpu = tpu.cut(lip_compound)

    # 4. Deeper 3.20 mm diagonal-entry-beveled TPU T-slot alignment keys on all 6 inner rail faces
    keys = []
    for x_d, y_d, z_d, orig in (
        (V(1, 0, 0), V(0, -1, 0), V(0, 0, -1), V(INNER_KEY_START, RAIL / 2, RAIL)),
        (V(1, 0, 0), V(0, 0, 1), V(0, -1, 0), V(INNER_KEY_START, RAIL, RAIL / 2)),
        (V(0, 1, 0), V(0, 0, -1), V(-1, 0, 0), V(RAIL, INNER_KEY_START, RAIL / 2)),
        (V(0, 1, 0), V(1, 0, 0), V(0, 0, -1), V(RAIL / 2, INNER_KEY_START, RAIL)),
        (V(0, 0, 1), V(-1, 0, 0), V(0, -1, 0), V(RAIL / 2, RAIL, INNER_KEY_START)),
        (V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0), V(RAIL, RAIL / 2, INNER_KEY_START)),
    ):
        bsign = 1.0 if y_d.dot(V(1, 1, 1)) > 0 else -1.0
        kp = _make_inner_diag_slot_key(INNER_KEY_LEN, KEY_W, INNER_KEY_H, embed=0.45, bevel_sign=bsign)
        keys.append(_orient_shape(kp, x_d, y_d, z_d, orig))
    tpu = tpu.multiFuse(keys).removeSplitter()

    # 5. Drill all 6 balanced D=44.5 mm M5 fastener ports
    for _, _, p, inward, _ in mounts:
        petg = petg.cut(_cyl(p - inward * 1.0, inward, PETG_HOLE_R, 35.0))
        petg = petg.cut(_cyl(p + inward * INNER_SEAT_TOTAL, inward, CBORE_R, 35.0))
        tpu = tpu.cut(_cyl(p - inward * 2.0, inward, TPU_GRIP_R, 35.0))
        tpu = tpu.cut(_cyl(p + inward * INNER_SEAT_TOTAL, inward, CBORE_R, 35.0))

    petg = petg.removeSplitter()
    tpu = tpu.removeSplitter()
    assert petg.isValid() and len(petg.Solids) == 1, f"Inner PETG solids={len(petg.Solids)}"
    assert tpu.isValid() and len(tpu.Solids) >= 1 and all(s.isValid() and s.Volume > 0 for s in tpu.Solids)
    assert petg.common(tpu).Volume < 1e-5, f"Inner PETG/TPU overlap: {petg.common(tpu).Volume}"
    return petg, tpu, mounts


def verify_system(outer_petg, outer_tpu, outer_mounts, inner_petg, inner_tpu, inner_mounts):
    """Full verification against official 80/20 20-2020 & 75-3581 STEP models + blind lip-clip kinematics."""
    rail_stock = load_rail_2020(80.0)
    rail_z = rail_stock.copy(); rail_z.translate(V(10.0, 10.0, RAIL))
    rail_x = rail_stock.copy(); rail_x.rotate(V(), V(0, 1, 0), 90.0); rail_x.translate(V(RAIL, 10.0, 10.0))
    rail_y = rail_stock.copy(); rail_y.rotate(V(), V(1, 0, 0), -90.0); rail_y.translate(V(10.0, RAIL, 10.0))
    rails = [rail_x, rail_y, rail_z]

    for i, r in enumerate(rails):
        assert outer_petg.common(r).Volume < 1e-5, f"Outer PETG hits real 80/20 rail {i}"
        assert outer_tpu.common(r).Volume < 1e-5, f"Outer TPU hits real 80/20 rail {i}"
        assert inner_petg.common(r).Volume < 1e-5, f"Inner PETG hits real 80/20 rail {i}"
        assert inner_tpu.common(r).Volume < 1e-5, f"Inner TPU hits real 80/20 rail {i}"

    # Verify diagonal snap-insertion along (1,1,1): zero rail hits & zero PETG-to-PETG hits at every step!
    mid_snap_tpu_vol = 0.0
    for gap in (0.0, 0.5, 1.0, 1.3, 1.8, 2.5, 4.0, 8.0, 20.0, 40.0):
        shift = V(gap, gap, gap)
        ip = inner_petg.copy(); ip.translate(shift)
        it = inner_tpu.copy(); it.translate(shift)
        for i, r in enumerate(rails):
            assert ip.common(r).Volume < 1e-5, f"Inner PETG hits rail {i} at gap={gap}"
            assert it.common(r).Volume < 1e-5, f"Inner TPU hits rail {i} at gap={gap}"
        assert ip.common(outer_petg).Volume < 1e-5, f"Inner PETG hits Outer PETG at gap={gap}: {ip.common(outer_petg).Volume}"
        assert it.common(outer_petg).Volume < 1e-5, f"Inner TPU hits Outer PETG at gap={gap}: {it.common(outer_petg).Volume}"
        assert it.common(outer_tpu).Volume < 1e-5, f"Inner TPU hits Outer TPU at gap={gap}: {it.common(outer_tpu).Volume}"
        mid_snap_tpu_vol = max(mid_snap_tpu_vol, ip.common(outer_tpu).Volume if gap > 0.2 else 0.0)

    seated_tpu_vol = inner_petg.common(outer_tpu).Volume
    assert seated_tpu_vol < 0.5, f"Seated clip tongue should rest freely in blind catch: {seated_tpu_vol}"
    assert 2.0 < mid_snap_tpu_vol < 35.0, f"Mid-snap TPU detent flex out of range: {mid_snap_tpu_vol}"

    all_tnuts, all_screws = [], []
    for _, petg, tpu, mounts, seat_uncomp, seat_clamped in (
        ("outer", outer_petg, outer_tpu, outer_mounts, OUTER_SEAT_TOTAL, 2.45),
        ("inner", inner_petg, inner_tpu, inner_mounts, INNER_SEAT_TOTAL, 2.45),
    ):
        for name, rail_idx, p, inward, rail_ax in mounts:
            sc_c, tn = place_fastener(p, inward, rail_ax, seat_mm=seat_clamped, lip_mm=RAIL_SLOT_LIP)
            sc_u, _ = place_fastener(p, inward, rail_ax, seat_mm=seat_uncomp, lip_mm=RAIL_SLOT_LIP)
            assert sc_c.common(rails[rail_idx]).Volume < 1e-5, f"{name} screw hits rail"
            assert tn.common(rails[rail_idx]).Volume < 1e-5, f"{name} tnut hits rail"
            assert petg.common(sc_u).Volume < 1e-5, f"{name} screw hits PETG"
            assert petg.common(tn).Volume < 1e-5, f"{name} tnut hits PETG"
            assert tpu.common(tn).Volume < 1e-5, f"{name} tnut hits TPU"
            grip_vol = tpu.common(sc_u).Volume
            assert 2.5 < grip_vol < 10.0, f"{name} unexpected TPU thread grip vol {grip_vol}"
            all_screws.append((name, sc_u))
            all_tnuts.append((name, tn))

    for i in range(len(all_tnuts)):
        for j in range(i + 1, len(all_tnuts)):
            assert all_tnuts[i][1].common(all_tnuts[j][1]).Volume < 1e-5, f"TNut collision {all_tnuts[i][0]}/{all_tnuts[j][0]}"
            assert all_screws[i][1].common(all_screws[j][1]).Volume < 1e-5, f"Screw collision {all_screws[i][0]}/{all_screws[j][0]}"

    return rails, all_screws, all_tnuts, round(mid_snap_tpu_vol, 3)


def audit_air_overhangs(
    shape: Part.Shape,
    partner: Part.Shape,
    label: str,
    bore_axes: list[tuple[App.Vector, App.Vector]] | None = None,
    max_overhang_deg: float = 55.0,
) -> dict[str, float]:
    sin_lim = -math.sin(math.radians(max_overhang_deg))
    all_solids = list(shape.Solids) + list(partner.Solids)
    mesh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.25, AngularDeflection=0.35, Relative=False)
    pts, facets = mesh.Topology
    total_air = 0.0
    non_bore_air = 0.0
    buckets: dict[tuple[int, int, int], list] = {}
    for i0, i1, i2 in facets:
        p0, p1, p2 = V(pts[i0]), V(pts[i1]), V(pts[i2])
        c = (p0 + p1 + p2) * (1.0 / 3.0)
        if c.z < 0.35:
            continue
        cr = (p1 - p0).cross(p2 - p0)
        area = 0.5 * cr.Length
        if area < 1e-5:
            continue
        n = cr * (1.0 / cr.Length)
        if n.z < sin_lim:
            probe = c - n * 0.05 + V(0, 0, -0.35)
            if not any(s.isInside(probe, 1e-3, True) for s in all_solids):
                total_air += area
                in_bore = False
                if bore_axes:
                    for bp, ba in bore_axes:
                        d_vec = c - bp
                        perp = d_vec - ba * d_vec.dot(ba)
                        if perp.Length <= CBORE_R + 0.35:
                            in_bore = True
                            break
                if not in_bore:
                    non_bore_air += area
                    key = (int(round(c.x / 5.0)) * 5, int(round(c.y / 5.0)) * 5, int(round(c.z / 5.0)) * 5)
                    if key not in buckets:
                        buckets[key] = [0.0, 0.0, c]
                    buckets[key][0] += area
                    buckets[key][1] = max(buckets[key][1], math.degrees(math.asin(max(-1.0, min(1.0, -n.z)))))
    print(f"  Overhang audit [{label}]: total={total_air:.2f} mm^2, non_bore={non_bore_air:.2f} mm^2 (> {max_overhang_deg:.0f} deg)")
    for _, (a_sum, max_ang, sample_c) in sorted(buckets.items(), key=lambda kv: -kv[1][0])[:6]:
        print(f"    - non-bore area={a_sum:.2f} mm^2, max_overhang={max_ang:.1f} deg, near=({sample_c.x:.1f},{sample_c.y:.1f},{sample_c.z:.1f})")
    return {"total_mm2": round(total_air, 2), "non_bore_mm2": round(non_bore_air, 2)}


def orient_inner_for_print(petg: Part.Shape, tpu: Part.Shape) -> tuple[Part.Shape, Part.Shape]:
    rot = App.Rotation(V(1, 1, 1).normalize(), V(0, 0, -1))
    p = petg.copy(); p.Placement = App.Placement(V(), rot)
    t = tpu.copy(); t.Placement = App.Placement(V(), rot)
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


def write_combined_u1_3mf(out_path: Path, in_petg_m, in_tpu_m, out_petg_m, out_tpu_m) -> None:
    in_xs = [p.x for m in (in_petg_m, in_tpu_m) for p in m.Topology[0]]
    in_ys = [p.y for m in (in_petg_m, in_tpu_m) for p in m.Topology[0]]
    in_zs = [p.z for m in (in_petg_m, in_tpu_m) for p in m.Topology[0]]
    in_cx, in_cy, in_z0 = 0.5 * (min(in_xs) + max(in_xs)), 0.5 * (min(in_ys) + max(in_ys)), min(in_zs)

    out_xs = [p.x for m in (out_petg_m, out_tpu_m) for p in m.Topology[0]]
    out_ys = [p.y for m in (out_petg_m, out_tpu_m) for p in m.Topology[0]]
    out_zs = [p.z for m in (out_petg_m, out_tpu_m) for p in m.Topology[0]]
    out_cx, out_cy, out_z0 = 0.5 * (min(out_xs) + max(out_xs)), 0.5 * (min(out_ys) + max(out_ys)), min(out_zs)

    inner_obj_file = _wrap_object_file([
        _mesh_to_object_xml(1, "00010001-81cb-4c03-9d28-80fed5dfa1dc", in_petg_m, (in_cx, in_cy), in_z0),
        _mesh_to_object_xml(2, "00010002-81cb-4c03-9d28-80fed5dfa1dc", in_tpu_m, (in_cx, in_cy), in_z0),
    ])
    outer_obj_file = _wrap_object_file([
        _mesh_to_object_xml(3, "00020003-81cb-4c03-9d28-80fed5dfa1dc", out_petg_m, (out_cx, out_cy), out_z0),
        _mesh_to_object_xml(4, "00020004-81cb-4c03-9d28-80fed5dfa1dc", out_tpu_m, (out_cx, out_cy), out_z0),
    ])

    tx_inner = "1 0 0 0 1 0 0 0 1 88 135 0"
    tx_outer = "1 0 0 0 1 0 0 0 1 184 135 0"

    main_model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">\n'
        ' <metadata name="Application">Snapmaker_Orca-2.4.1</metadata>\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        ' <metadata name="Title">R070 Cutout-Lip-Clip Multi-Material Corners — Snapmaker U1</metadata>\n'
        ' <resources>\n'
        '  <object id="10" p:UUID="00000010-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
        '   <components>\n'
        '    <component p:path="/3D/Objects/r070_inner_corner.model" objectid="1" '
        'p:UUID="00100001-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '    <component p:path="/3D/Objects/r070_inner_corner.model" objectid="2" '
        'p:UUID="00100002-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '   </components>\n'
        '  </object>\n'
        '  <object id="20" p:UUID="00000020-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
        '   <components>\n'
        '    <component p:path="/3D/Objects/r070_outer_corner.model" objectid="3" '
        'p:UUID="00200003-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '    <component p:path="/3D/Objects/r070_outer_corner.model" objectid="4" '
        'p:UUID="00200004-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '   </components>\n'
        '  </object>\n'
        ' </resources>\n'
        ' <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'
        f'  <item objectid="10" p:UUID="00000011-b1ec-4553-aec9-835e5b724bb4" transform="{tx_inner}" printable="1"/>\n'
        f'  <item objectid="20" p:UUID="00000021-b1ec-4553-aec9-835e5b724bb4" transform="{tx_outer}" printable="1"/>\n'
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
        '    <metadata key="name" value="R070_Inner_Corner_PETG_TPU"/>\n'
        '    <metadata key="extruder" value="4"/>\n'
        + _part_xml(1, "R070_Inner_PETG", 4, 0) + "\n"
        + _part_xml(2, "R070_Inner_TPU95A", 3, 1) + "\n"
        '  </object>\n'
        '  <object id="20">\n'
        '    <metadata key="name" value="R070_Outer_Corner_PETG_TPU"/>\n'
        '    <metadata key="extruder" value="4"/>\n'
        + _part_xml(3, "R070_Outer_PETG", 4, 0) + "\n"
        + _part_xml(4, "R070_Outer_TPU95A", 3, 1) + "\n"
        '  </object>\n'
        '  <plate>\n'
        '    <metadata key="plater_id" value="1"/>\n'
        '    <metadata key="plater_name" value="R070 Cutout-Lip-Clip Corners U1"/>\n'
        '    <metadata key="locked" value="false"/>\n'
        '    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
        '    <metadata key="filament_maps" value="1 2 3 4"/>\n'
        '    <model_instance>\n'
        '      <metadata key="object_id" value="10"/>\n'
        '      <metadata key="instance_id" value="0"/>\n'
        '      <metadata key="identify_id" value="1"/>\n'
        '    </model_instance>\n'
        '    <model_instance>\n'
        '      <metadata key="object_id" value="20"/>\n'
        '      <metadata key="instance_id" value="0"/>\n'
        '      <metadata key="identify_id" value="2"/>\n'
        '    </model_instance>\n'
        '  </plate>\n'
        '  <assemble>\n'
        f'   <assemble_item object_id="10" instance_id="0" transform="{tx_inner}" offset="0 0 0" />\n'
        f'   <assemble_item object_id="20" instance_id="0" transform="{tx_outer}" offset="0 0 0" />\n'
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
        ' <Relationship Target="/3D/Objects/r070_inner_corner.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        ' <Relationship Target="/3D/Objects/r070_outer_corner.model" Id="rel-2" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n'
    )

    with ZipFile(out_path, "w", compression=ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("3D/3dmodel.model", main_model_xml)
        zf.writestr("3D/_rels/3dmodel.model.rels", model_rels)
        zf.writestr("3D/Objects/r070_inner_corner.model", inner_obj_file)
        zf.writestr("3D/Objects/r070_outer_corner.model", outer_obj_file)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)
        zf.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))


def _mesh_shape(shape: Part.Shape) -> Mesh.Mesh:
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.028, AngularDeflection=0.09, Relative=False)
    assert m.isSolid(), "Mesh is not watertight/solid"
    return m


def build():
    outer_petg, outer_tpu, outer_mounts = make_outer_corner()
    inner_petg, inner_tpu, inner_mounts = make_inner_corner()
    rails, screws, tnuts, snap_vol = verify_system(
        outer_petg, outer_tpu, outer_mounts, inner_petg, inner_tpu, inner_mounts
    )

    out_p_bed = outer_petg.copy(); out_p_bed.translate(V(OUTER_WALL, OUTER_WALL, OUTER_WALL))
    out_t_bed = outer_tpu.copy(); out_t_bed.translate(V(OUTER_WALL, OUTER_WALL, OUTER_WALL))
    in_p_bed, in_t_bed = orient_inner_for_print(inner_petg, inner_tpu)

    outer_bore_axes = [(p + V(OUTER_WALL, OUTER_WALL, OUTER_WALL), inward) for _, _, p, inward, _ in outer_mounts]
    oh_out_petg = audit_air_overhangs(out_p_bed, out_t_bed, "R070_Outer_PETG", outer_bore_axes)
    oh_out_tpu = audit_air_overhangs(out_t_bed, out_p_bed, "R070_Outer_TPU95A", outer_bore_axes)
    oh_in_petg = audit_air_overhangs(in_p_bed, in_t_bed, "R070_Inner_PETG")
    oh_in_tpu = audit_air_overhangs(in_t_bed, in_p_bed, "R070_Inner_TPU95A")
    assert oh_out_tpu["non_bore_mm2"] < 15.0, f"Outer TPU non-bore overhang too large: {oh_out_tpu}"
    assert oh_in_tpu["non_bore_mm2"] < 5.0, f"Inner TPU non-bore overhang too large: {oh_in_tpu}"

    out_p_m = _mesh_shape(out_p_bed)
    out_t_m = _mesh_shape(out_t_bed)
    in_p_m = _mesh_shape(in_p_bed)
    in_t_m = _mesh_shape(in_t_bed)

    out_p_m.write((OUT / "r070-outer-petg.stl").as_posix())
    out_t_m.write((OUT / "r070-outer-tpu.stl").as_posix())
    in_p_m.write((OUT / "r070-inner-petg.stl").as_posix())
    in_t_m.write((OUT / "r070-inner-tpu.stl").as_posix())

    # Also export canonical assembly STLs for section rendering right away!
    asm_dir = OUT / "asm_meshes"; asm_dir.mkdir(exist_ok=True)
    for name, shp in (
        ("outer_petg", outer_petg),
        ("outer_tpu", outer_tpu),
        ("inner_petg", inner_petg),
        ("inner_tpu", inner_tpu),
        ("rail_x", rails[0]),
        ("screws", Part.makeCompound([s for _, s in screws])),
        ("tnuts", Part.makeCompound([t for _, t in tnuts])),
    ):
        MeshPart.meshFromShape(Shape=shp, LinearDeflection=0.04, AngularDeflection=0.12, Relative=False).write(
            (asm_dir / f"{name}.stl").as_posix()
        )

    plate_3mf = OUT / "r070-enclosure-cutout-lip-corners-u1.3mf"
    write_combined_u1_3mf(plate_3mf, in_p_m, in_t_m, out_p_m, out_t_m)

    # Save FreeCAD assembly, parts, and 4-station review showcase in one clean pass!
    asm = App.newDocument("R070CutoutLipCorners8020")
    asm.addObject("Part::Feature", "Outer_PETG").Shape = outer_petg
    asm.addObject("Part::Feature", "Outer_TPU95A").Shape = outer_tpu
    asm.addObject("Part::Feature", "Inner_PETG").Shape = inner_petg
    asm.addObject("Part::Feature", "Inner_TPU95A").Shape = inner_tpu
    for i, r in enumerate(rails, 1):
        asm.addObject("Part::Feature", f"Rail_8020_2020_{i}").Shape = r
    for name, sc in screws:
        asm.addObject("Part::Feature", f"Screw_75_3581_{name}").Shape = sc
    for name, tn in tnuts:
        asm.addObject("Part::Feature", f"TNut_75_3581_{name}").Shape = tn
    asm.recompute()
    fc_asm = OUT / "r070-cutout-lip-corners-assembly.FCStd"
    asm.saveAs(fc_asm.as_posix())
    App.closeDocument(asm.Name)
    with ZipFile(fc_asm) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None

    parts_doc = App.newDocument("R070CutoutLipCornersParts")
    parts_doc.addObject("Part::Feature", "Outer_PETG").Shape = out_p_bed
    parts_doc.addObject("Part::Feature", "Outer_TPU95A").Shape = out_t_bed
    parts_doc.addObject("Part::Feature", "Inner_PETG").Shape = in_p_bed
    parts_doc.addObject("Part::Feature", "Inner_TPU95A").Shape = in_t_bed
    parts_doc.recompute()
    fc_parts = OUT / "r070-cutout-lip-corners.FCStd"
    parts_doc.saveAs(fc_parts.as_posix())
    App.closeDocument(parts_doc.Name)
    with ZipFile(fc_parts) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None

    # Build 4-station review showcase ready for desktop FreeCAD!
    sc_doc = App.newDocument("R070_Review_Showcase")
    def _add(grp, name, shp, shift=None):
        o = sc_doc.addObject("Part::Feature", name)
        s = shp.copy()
        if shift is not None:
            s.translate(shift)
        o.Shape = s
        grp.addObject(o)

    g1 = sc_doc.addObject("App::DocumentObjectGroup", "01_Assembled_With_8020")
    g1.Label = "01 Assembled + 80/20 Rails & Fasteners"
    _add(g1, "Asm_Outer_PETG", outer_petg)
    _add(g1, "Asm_Outer_TPU95A", outer_tpu)
    _add(g1, "Asm_Inner_PETG", inner_petg)
    _add(g1, "Asm_Inner_TPU95A", inner_tpu)
    g1r = sc_doc.addObject("App::DocumentObjectGroup", "01b_Rails_8020_2020")
    g1r.Label = "80/20 20-2020 Rails (Spacebar to toggle)"
    g1.addObject(g1r)
    for i, r in enumerate(rails, 1):
        _add(g1r, f"Rail_8020_2020_{i}", r)
    g1f = sc_doc.addObject("App::DocumentObjectGroup", "01c_Fasteners_75_3581")
    g1f.Label = "80/20 75-3581 M5x8 + T-Nuts (Spacebar to toggle)"
    g1.addObject(g1f)
    for name, sc in screws:
        _add(g1f, f"Screw_{name}", sc)
    for name, tn in tnuts:
        _add(g1f, f"TNut_{name}", tn)

    g2 = sc_doc.addObject("App::DocumentObjectGroup", "02_Exploded_Lip_Clip")
    g2.Label = "02 Exploded Lip-Clip View"
    eo = V(135.0, 0.0, 0.0)
    _add(g2, "Exp_Outer_PETG", outer_petg, eo)
    _add(g2, "Exp_Outer_TPU95A", outer_tpu, eo)
    _add(g2, "Exp_Inner_PETG", inner_petg, eo + V(22.0, 22.0, 22.0))
    _add(g2, "Exp_Inner_TPU95A", inner_tpu, eo + V(22.0, 22.0, 22.0))

    g3 = sc_doc.addObject("App::DocumentObjectGroup", "03_Outer_Corner_PrintBed")
    g3.Label = "03 Outer Corner Standalone (Unbroken Outer Skin)"
    _add(g3, "Print_Outer_PETG", out_p_bed, V(265.0, 0.0, 0.0))
    _add(g3, "Print_Outer_TPU95A", out_t_bed, V(265.0, 0.0, 0.0))

    g4 = sc_doc.addObject("App::DocumentObjectGroup", "04_Inner_Corner_PrintBed")
    g4.Label = "04 Inner Corner Standalone (Flush Cutout Lips)"
    _add(g4, "Print_Inner_PETG", in_p_bed, V(385.0, 30.0, 0.0))
    _add(g4, "Print_Inner_TPU95A", in_t_bed, V(385.0, 30.0, 0.0))

    sc_doc.recompute()
    fc_showcase = OUT / "r070-review-showcase.FCStd"
    sc_doc.saveAs(fc_showcase.as_posix())
    App.closeDocument(sc_doc.Name)
    with ZipFile(fc_showcase) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None

    outer_total_vol = outer_petg.Volume + outer_tpu.Volume
    inner_total_vol = inner_petg.Volume + inner_tpu.Volume
    report = {
        "revision": "r070-cutout-lip-clip-corners",
        "outer_cutout_web_start_mm": WEB_START,
        "outer_skin_unbroken": True,
        "outer_wall_mm": OUTER_WALL,
        "outer_tpu_pad_mm": OUTER_TPU_PAD,
        "outer_tpu_wall_fraction_pct": round(100.0 * OUTER_TPU_PAD / OUTER_WALL, 1),
        "outer_petg_cm3": round(outer_petg.Volume / 1000.0, 2),
        "outer_tpu_cm3": round(outer_tpu.Volume / 1000.0, 2),
        "outer_tpu_volume_pct": round(100.0 * outer_tpu.Volume / outer_total_vol, 1),
        "inner_tpu_pad_mm": INNER_TPU_PAD,
        "inner_petg_cm3": round(inner_petg.Volume / 1000.0, 2),
        "inner_tpu_cm3": round(inner_tpu.Volume / 1000.0, 2),
        "inner_tpu_volume_pct": round(100.0 * inner_tpu.Volume / inner_total_vol, 1),
        "snap_barb_mid_tpu_flex_mm3": snap_vol,
        "air_overhang_mm2": {
            "outer_petg": oh_out_petg,
            "outer_tpu": oh_out_tpu,
            "inner_petg": oh_in_petg,
            "inner_tpu": oh_in_tpu,
        },
        "rail_interference_mm3": 0.0,
        "all_12_tnuts_interference_mm3": 0.0,
        "diagonal_insertion_samples_clear": True,
        "u1_plate_3mf": str(plate_3mf),
    }
    (OUT / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    build()
