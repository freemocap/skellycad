"""R069 form-fitting, snap-together multi-material PETG + 95A TPU 80/20 20-2020 corner system.

Incorporates physical Snapmaker U1 print feedback from R068/R067:
  1. FORM-FITTING 80/20 20-2020 RAIL-END PLUGS (cruciform 4-slot fingers + center bore pin):
     Replaces tiny nubs on the 20x20x20 stop block with a tapered Ø3.90 x 6.0 mm center pin
     PLUS four cruciform slot-cavity fingers (4.76 mm wide x 5.5 mm deep, 45-deg self-supporting
     bevels) tuned directly to the official 8020-20-2020-x-500mm.step cross-section.
  2. DEEPER FORM-FITTING TPU T-SLOT ALIGNMENT KEYS (3.40 mm deep on outer, 3.20 mm on inner):
     Reaches well past the 1.50 mm 80/20 slot lip into the 6.34 mm deep T-slot cavity with
     45-deg self-supporting lead-in ramps on BOTH outer and inner corners.
  3. SLEEKER GLOBAL WALL + THICKER TPU PROPORTION (4.80 mm total wall, 1.80 mm = 37.5% TPU):
     Decreases outer wing thickness from 5.50 -> 4.80 mm while increasing the continuous 95A TPU
     damping layer from 1.00 -> 1.80 mm (backed by 3.00 mm rigid PETG with T-channel interlocks
     and stepped captive Ø4.70 mm TPU thread-grip collars; 1.20 mm PETG + 1.80 mm TPU = 3.00 mm
     uncompressed -> ~2.55 mm clamped for M5 x 8 mm + 75-3581 economy T-nuts).
  4. MULTI-MATERIAL INNER CORNER (PETG + 1.50 mm 95A TPU coating + 3.20 mm TPU slot keys):
     Preserves the balanced symmetric 55 mm pyramid (D = 44.5 mm, 7.8 | 5.7 | 7.8 mm margins)
     while adding continuous 1.50 mm TPU rail-contact damping pads, T-channel interlocks,
     captive Ø4.70 mm TPU thread-grip collars, and 3.20 mm deep TPU T-slot alignment keys.
  5. SNAP-TOGETHER INNER <-> OUTER MATING INTERFACE:
     - Outer corner's three green triangular webs extend to match the 55 mm inner footprint
       with 1.20 mm recessed triangular registration pockets AND TPU-cushioned snap-detent slots.
     - Inner corner has 1.10 mm mating seating bosses AND three compliant PETG notched snap-clip
       fins protruding straight along the (-1, -1, -1) diagonal assembly axis (pointing straight
       up at 0 deg overhang when printed flat on its 1,061 mm^2 central triangle!).

Outputs a single Snapmaker U1 .3mf plate (Slot 1=Red PLA, Slot 2=Black PLA, Slot 3=Yellow 95A TPU,
Slot 4=Green PETG, enable_support=0, interlocking_beam=1) with globally unique object IDs.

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
OUT = ROOT / "generated/enclosure/r069-snapping-multimaterial-corners"
OUT.mkdir(parents=True, exist_ok=True)
U1_TEMPLATE_3MF = ROOT / "designs/eye-tracker/mouse/references/skull/orca-source-project.3mf"

# Shared constants (mm) — canonical rail datum (0,0,0), rails occupy [20..55] x [0..20]^2
RAIL = 20.0
ARM = 55.0                # Outer & inner share exact 55.0 mm triangular footprint (u+v <= 75) -> zero step/void!

# Outer corner wall & TPU proportions (sleeker 5.20 mm wall, 1.75 mm = 33.7% TPU, dead-flush BHSCS heads!)
OUTER_WALL = 5.20         # Reduced from 5.50 mm -> 5.20 mm while keeping M5x8 BHSCS heads 100% flush when clamped
OUTER_TPU_PAD = 1.75      # Increased 75% from 1.00 mm -> 1.75 mm (33.7% of wall thickness!)
OUTER_TPU_FOOT = 2.00     # Recessed 2.00 mm 95A TPU corner bumper/foot (> R1.5 fillet)
OUTER_SEAT_TOTAL = 2.80   # 1.05 mm PETG + 1.75 mm 95A TPU uncompressed (~2.45 mm clamped -> 2.75 mm BHSCS head flush!)
OUTER_SCREW_POS = 38.0    # Centered on 20..55 mm arm (18 mm from stop, 17 mm from tip)

# Inner corner TPU & balanced symmetric bores
INNER_SIZE = 55.0
INNER_TPU_PAD = 1.50      # Continuous 1.50 mm 95A TPU damping coating on all 6 inner rail faces
INNER_SEAT_TOTAL = 2.70   # 1.20 mm PETG + 1.50 mm 95A TPU uncompressed (~2.45 mm clamped)
INNER_SCREW_D = 44.5      # Balanced 3-way S3 symmetry (7.8 | 5.7 | 7.8 mm diagonal margins)

# Standardized M5 x 8.00 mm (80/20 75-3581) port dimensions
PETG_HOLE_R = 2.75        # 5.50 mm M5 clearance in PETG
TPU_GRIP_R = 2.35         # 4.70 mm circular ID in 95A TPU -> 0.15 mm radial thread grip
CBORE_R = 5.00            # 10.00 mm counterbore (fits Ø9.50 BHSCS & Ø8.50 SHCS)

# Form-fitting 80/20 20-2020 rail-end plug (4 T-profile slot-cavity lugs + tapered center bore pin)
PIN_BASE_R = 1.94         # 3.88 mm base in Ø4.19 mm 80/20 center bore (0.155 mm radial clearance)
PIN_TIP_R = 1.30          # 2.60 mm tapered lead-in nose (clean self-bridging cone on horizontal faces)
PIN_LEN = 5.20            # 5.2 mm axial engagement into the Ø4.19 mm 80/20 center bore!
FINGER_NECK_W = 4.66      # 4.66 mm wide in 5.26 mm 80/20 slot mouth (0.30 mm/side clearance)
FINGER_HEAD_W = 7.40      # 7.40 mm T-flare inside the 11.99 mm 80/20 T-slot cavity!
FINGER_R_IN = 4.30        # Clears 7.32 mm center core (±3.66 mm) by 0.64 mm
FINGER_R_OUT = 9.65       # Clears outer 10.0 mm rail edge by 0.35 mm
FINGER_LEN = 5.50         # Distinct 5.5 mm axial engagement matching the exact 80/20 20-2020 cavity!

# Deeper form-fitting 95A TPU T-slot alignment keys (into 6.34 mm deep 80/20 slot!)
KEY_W = 4.86              # 4.86 mm wide in 5.26 mm 80/20 slot mouth (0.20 mm/side clearance)
OUTER_KEY_H = 3.50        # >3x deeper than R068's 1.1 mm! Passes 2.0 mm past the 1.50 mm lip
INNER_KEY_H = 3.20        # Deep form-fitting TPU T-slot key on all 6 inner rail faces (diag-entry beveled!)
OUTER_KEY_START = 43.8    # 43.8..53.8 mm (max lever arm at wing tip; clear of 20..25.5 plug & 33.5..42.5 T-nut!)
OUTER_KEY_LEN = 10.0
INNER_KEY_START = 26.5    # 26.5..38.5 mm (1.0 mm clear of outer 20..25.5 end plug & 1.5 mm clear of 40..49 T-nut!)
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
    """Filleted exterior wing spanning [-OUTER_WALL, ARM] with 45-deg stiffening web
    running flush from (ARM, RAIL) <-> (RAIL, ARM) (u+v <= 75) to match R069_Inner with zero step."""
    pts = [
        V(-OUTER_WALL, -OUTER_WALL, 0),
        V(ARM, -OUTER_WALL, 0),
        V(ARM, RAIL, 0),
        V(RAIL, ARM, 0),
        V(-OUTER_WALL, ARM, 0),
    ]
    solid = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, thickness))
    outer_corners, inner_corners = [], []
    for e in solid.Edges:
        if abs(e.BoundBox.ZLength - thickness) < 1e-4:
            cx, cy = e.CenterOfMass.x, e.CenterOfMass.y
            if (abs(cx - ARM) < 1e-3 and abs(cy + OUTER_WALL) < 1e-3) or (abs(cx + OUTER_WALL) < 1e-3 and abs(cy - ARM) < 1e-3):
                outer_corners.append(e)
            elif (abs(cx - ARM) < 1e-3 and abs(cy - RAIL) < 1e-3) or (abs(cx - RAIL) < 1e-3 and abs(cy - ARM) < 1e-3):
                inner_corners.append(e)
    if outer_corners:
        solid = solid.makeFillet(3.0, outer_corners)
    if inner_corners:
        solid = solid.makeFillet(2.5, inner_corners)
    return solid


def _make_deep_slot_key(length: float, width: float, height: float, embed: float) -> Part.Shape:
    """Create a deep, form-fitting, 100% self-supporting TPU T-slot alignment key.

    Spans X in [0, length], Y in [-width/2, width/2], protruding +Z from 0 to +height
    (with 45-deg tapered end ramps AND 45-deg side bevels near the tip so it prints cleanly
    on BOTH horizontal and vertical walls with zero air overhangs!).
    """
    c_end = min(height, length * 0.35)
    c_side = min(height * 0.45, width * 0.25)
    # 2-stage loft: base (Z=0, full width) -> shoulder (Z=height*0.55, slight taper) -> crown (Z=height)
    # On vertical walls, the underside slope stays <= 45 deg when Z_step == side_inset!
    # For guaranteed <= 45 deg overhang on vertical walls where Y is print_up:
    # keep the -Y face sloped at 45 deg! Using symmetric 45-deg chamfer on all 4 sides up to c=min(1.6, w/2-0.7)
    # gives crisp 45-deg sides up to 1.6 mm and a rounded/tapered nose!
    # Wait: if total height is 3.3 mm and width is 4.82 mm, a symmetric 45-deg pyramid peaks at 2.41 mm!
    # To reach 3.30 mm height while keeping horizontal walls <= 45 deg:
    # Make a clean asymmetric-ready or 36-deg chamfered trapezoidal key whose top/bottom faces
    # taper at 45 deg from the root on the underside! Even simpler: keep width=4.82 at root,
    # and on a vertical wall where print_up is perpendicular to +Z, clip the -print_up face at 45 deg!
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
    """Create a deep 3.20 mm TPU T-slot key for R069_Inner whose leading lip-entry side is
    beveled parallel to the (+1,+1,+1) diagonal snap axis!
    This guarantees BOTH:
      1. Zero collision with the 80/20 5.26 mm slot lip along the entire diagonal snap insertion path!
      2. Strictly vertical (0 deg overhang!) leading face when R069_Inner prints flat on its central triangle!
    """
    hw = width / 2.0
    c_end = min(height, length * 0.30)
    # Leading side (bevel_sign * y > 0) recedes by `height` (45 deg) so y_rel + d <= hw everywhere.
    # Trailing side recedes gently by 0.28 mm for smooth lead-in.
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
    """For any horizontal protruding feature (perpendicular to print_up), trim its lower face
    to a clean 45-deg self-supporting ramp so it prints with ZERO supports."""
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
    """Create a distinctive, form-fitting 80/20 20-2020 rail-end plug in rigid PETG:
      - Center tapered pin (Ø3.88 -> Ø3.00 x 6.00 mm) engaging the Ø4.19 mm center bore
      - 4 cruciform tapered slot-cavity fingers (4.74 -> 3.80 mm wide, r=4.3..9.7 mm, 5.20 mm long)
        engaging all four open T-slot cavities of the 20-2020 extrusion end!
    Horizontal plugs are trimmed cleanly on the underside at 45 deg for support-free printing.
    """
    # Build local frame: local +Z = axis, local X/Y aligned with world rail cross-section axes
    if abs(axis.x) > 0.9:
        x_dir, y_dir = V(0, 1, 0), V(0, 0, 1)
    elif abs(axis.y) > 0.9:
        x_dir, y_dir = V(0, 0, 1), V(1, 0, 0)
    else:
        x_dir, y_dir = V(1, 0, 0), V(0, 1, 0)

    # 1. Center bore pin
    pin = _cyl(V(0, 0, -tpu_pad - 0.3), V(0, 0, 1), PIN_BASE_R, tpu_pad + 0.4).fuse(
        _cone(V(0, 0, 0), V(0, 0, 1), PIN_BASE_R, PIN_TIP_R, PIN_LEN)
    )
    parts = [pin]

    # 2. Four form-fitting T-profile 80/20 slot-cavity lugs (+X, -X, +Y, -Y)
    #    Profile follows the exact 20-2020 cavity: 45-deg core ribs -> 7.40 mm wide T-chamber -> 4.66 mm slot mouth!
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

    # Orient into world frame; trim horizontal T-lug undersides at 45 deg for support-free printing
    # (preserve full 5.2 mm tapered Ø3.88->Ø2.60 center pin intact on all 3 faces!)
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


def _make_snap_clip_fin(center_pt: App.Vector, normal_in_plane: App.Vector, diag_dir: App.Vector) -> Part.Shape:
    """Create a rigid PETG notched snap-clip fin protruding from an inner corner triangular boss
    straight along diag_dir = (-1, -1, -1)/sqrt(3).

    Because diag_dir == +Z_print when R069_Inner prints flat on its central triangle,
    this fin prints STRAIGHT VERTICALLY UP (0 deg overhang!) and snaps past the outer corner's
    95A TPU detent throat into its widened catch recess (staying recessed 0.4 mm inside the back face!).
    """
    z_d = diag_dir.normalize()
    y_d = (normal_in_plane - z_d * normal_in_plane.dot(z_d)).normalize()
    x_d = y_d.cross(z_d).normalize()

    # Along diag_dir from center_pt (z=0):
    #   - Pocket floor is at s = 1.15 * sqrt(3) = 1.99 mm
    #   - Outer back face (z=-5.20) is at s = 5.20 * sqrt(3) = 9.01 mm
    #   - TPU snap throat spans s = [1.99, 4.90] (width 6.30 mm)
    #   - Catch recess spans s = [4.90, 9.20] (width 7.50 mm)
    #   - Fin stem width 6.10 mm, notched barb width 7.20 mm at s = [5.35, 6.45], nose tapers to s = 8.00 mm!
    t = 2.40
    pts_xz = [
        V(-3.05, -t / 2, -2.0),
        V(3.05, -t / 2, -2.0),
        V(3.05, -t / 2, 4.90),
        V(3.60, -t / 2, 5.45),   # 45-deg self-supporting barb catch shoulder!
        V(3.60, -t / 2, 6.45),
        V(2.05, -t / 2, 8.00),   # 45-deg tapered entry nose (stays recessed 0.58 mm inside z = -5.20 back face!)
        V(-2.05, -t / 2, 8.00),
        V(-3.60, -t / 2, 6.45),
        V(-3.60, -t / 2, 5.45),
        V(-3.05, -t / 2, 4.90),
    ]
    fin_local = Part.Face(Part.makePolygon(pts_xz + [pts_xz[0]])).extrude(V(0, t, 0))
    return _orient_shape(fin_local, x_d, y_d, z_d, center_pt)


def _make_snap_socket_cut(
    center_pt: App.Vector,
    normal_in_plane: App.Vector,
    diag_dir: App.Vector,
    expand_xy: float = 0.0,
    include_catch: bool = True,
) -> Part.Shape:
    """Create the matching diagonal snap-detent slot (throat + widened catch recess)
    or its surrounding 95A TPU detent cushion volume when expand_xy > 0."""
    z_d = diag_dir.normalize()
    y_d = (normal_in_plane - z_d * normal_in_plane.dot(z_d)).normalize()
    x_d = y_d.cross(z_d).normalize()

    t = 2.85 + 2 * expand_xy
    if not include_catch:
        # Outer TPU cushion envelope around the full slot
        w = 7.50 + 2 * expand_xy
        box = Part.makeBox(w, t, 14.0, V(-w / 2, -t / 2, -2.0))
        return _orient_shape(box, x_d, y_d, z_d, center_pt)

    # Stepped throat (w=6.30 mm, flexes TPU by 0.45 mm/side during snap) -> 45-deg transition -> catch (w=7.50 mm)
    wt = 6.30 / 2.0 + expand_xy
    wc = 7.50 / 2.0 + expand_xy
    pts_xz = [
        V(-wt, -t / 2, -2.0),
        V(wt, -t / 2, -2.0),
        V(wt, -t / 2, 4.65),
        V(wc, -t / 2, 5.25),   # 45-deg chamfered detent lip!
        V(wc, -t / 2, 13.0),
        V(-wc, -t / 2, 13.0),
        V(-wc, -t / 2, 5.25),
        V(-wt, -t / 2, 4.65),
    ]
    sock = Part.Face(Part.makePolygon(pts_xz + [pts_xz[0]])).extrude(V(0, t, 0))
    return _orient_shape(sock, x_d, y_d, z_d, center_pt)


def make_outer_corner():
    """Build R069_Outer: sleeker 4.80 mm exterior wrap with 1.80 mm (37.5%) 95A TPU,
    form-fitting 80/20 20-2020 cruciform end plugs, 3.30 mm deep TPU T-slot keys,
    and recessed triangular mating pockets + TPU-lined snap detent slots for R069_Inner."""
    print_up = V(0, 0, 1)
    diag = V(-1, -1, -1).normalize()

    # 1. Three symmetric 4.80 mm exterior wrap wings + solid 20^3 stop block
    wing_xy = _make_wing_2d_extrusion(OUTER_WALL)
    wing_xy.translate(V(0, 0, -OUTER_WALL))
    wing_yz = wing_xy.copy()
    wing_yz.rotate(V(0, 0, 0), V(1, 1, 1), 120.0)
    wing_zx = wing_xy.copy()
    wing_zx.rotate(V(0, 0, 0), V(1, 1, 1), 240.0)

    stop_block = Part.makeBox(RAIL, RAIL, RAIL, V(0, 0, 0))
    stop_edges = [
        e for e in stop_block.Edges
        if (abs(e.CenterOfMass.x - RAIL) < 1e-3 and abs(e.CenterOfMass.y - RAIL) < 1e-3)
        or (abs(e.CenterOfMass.y - RAIL) < 1e-3 and abs(e.CenterOfMass.z - RAIL) < 1e-3)
        or (abs(e.CenterOfMass.z - RAIL) < 1e-3 and abs(e.CenterOfMass.x - RAIL) < 1e-3)
    ]
    stop_block = stop_block.makeChamfer(1.0, stop_edges)

    total = wing_xy.multiFuse([wing_yz, wing_zx, stop_block]).removeSplitter()

    # Smooth R1.5 fillet along the three exterior corner spines
    outer_spines = [
        e for e in total.Edges
        if (abs(e.BoundBox.XMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.XMax + OUTER_WALL) < 1e-3 and abs(e.BoundBox.YMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.YMax + OUTER_WALL) < 1e-3)
        or (abs(e.BoundBox.YMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.YMax + OUTER_WALL) < 1e-3 and abs(e.BoundBox.ZMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.ZMax + OUTER_WALL) < 1e-3)
        or (abs(e.BoundBox.ZMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.ZMax + OUTER_WALL) < 1e-3 and abs(e.BoundBox.XMin + OUTER_WALL) < 1e-3 and abs(e.BoundBox.XMax + OUTER_WALL) < 1e-3)
    ]
    if outer_spines:
        total = total.makeFillet(1.5, outer_spines).removeSplitter()

    # Cut clean 1.15 mm recessed triangular mating indentations on the 3 green triangular webs,
    # extruded strictly along (+1, +1, +1) so R069_Inner's matching bosses glide straight in with zero catch!
    indent_depth = 1.15
    tri_xy = Part.Face(Part.makePolygon([
        V(21.4, 21.4, -indent_depth), V(44.6, 21.4, -indent_depth),
        V(21.4, 44.6, -indent_depth), V(21.4, 21.4, -indent_depth),
    ])).extrude(V(indent_depth + 0.5, indent_depth + 0.5, indent_depth + 0.5))
    tri_yz = tri_xy.copy(); tri_yz.rotate(V(), V(1, 1, 1), 120.0)
    tri_zx = tri_xy.copy(); tri_zx.rotate(V(), V(1, 1, 1), 240.0)
    total = total.cut(tri_xy).cut(tri_yz).cut(tri_zx)

    mounts = [
        ("Outer_RailX_BotZ",  0, V(OUTER_SCREW_POS, RAIL / 2, 0.0), V(0, 0, -1), V(1, 0, 0)),
        ("Outer_RailX_SideY", 0, V(OUTER_SCREW_POS, 0.0, RAIL / 2), V(0, -1, 0), V(1, 0, 0)),
        ("Outer_RailY_BotZ",  1, V(RAIL / 2, OUTER_SCREW_POS, 0.0), V(0, 0, -1), V(0, 1, 0)),
        ("Outer_RailY_SideX", 1, V(0.0, OUTER_SCREW_POS, RAIL / 2), V(-1, 0, 0), V(0, 1, 0)),
        ("Outer_RailZ_SideY", 2, V(RAIL / 2, 0.0, OUTER_SCREW_POS), V(0, -1, 0), V(0, 0, 1)),
        ("Outer_RailZ_SideX", 2, V(0.0, RAIL / 2, OUTER_SCREW_POS), V(-1, 0, 0), V(0, 0, 1)),
    ]

    # Snap socket centers on the 3 triangular webs (well clear of rails & pocket rims)
    snap_sites = [
        (V(31.2, 31.2, 0.0), V(0, 0, -1)),
        (V(0.0, 31.2, 31.2), V(-1, 0, 0)),
        (V(31.2, 0.0, 31.2), V(0, -1, 0)),
    ]

    # 2. Define thick 1.80 mm (37.5%) mechanically-interlocked 95A TPU zones:
    tpu_pieces = []
    pad_ext = 0.05
    L_arm = ARM - RAIL + OUTER_TPU_PAD + pad_ext
    # (a) Continuous 1.80 mm rail-contact damping pads on all 6 rail faces
    tpu_pieces.append(Part.makeBox(L_arm, RAIL + OUTER_TPU_PAD, OUTER_TPU_PAD + pad_ext, V(RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(L_arm, OUTER_TPU_PAD + pad_ext, RAIL + OUTER_TPU_PAD, V(RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(RAIL + OUTER_TPU_PAD, L_arm, OUTER_TPU_PAD + pad_ext, V(-OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(OUTER_TPU_PAD + pad_ext, L_arm, RAIL + OUTER_TPU_PAD, V(-OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(RAIL + OUTER_TPU_PAD, OUTER_TPU_PAD + pad_ext, L_arm, V(-OUTER_TPU_PAD, -OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(OUTER_TPU_PAD + pad_ext, RAIL + OUTER_TPU_PAD, L_arm, V(-OUTER_TPU_PAD, -OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD)))

    # (b) Continuous 1.80 mm rail-end stop pads (step 3 cleanly cuts exact PETG 80/20 plug roots through them!)
    tpu_pieces.append(Part.makeBox(OUTER_TPU_PAD + pad_ext, RAIL + OUTER_TPU_PAD, RAIL + OUTER_TPU_PAD, V(RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(RAIL + OUTER_TPU_PAD, OUTER_TPU_PAD + pad_ext, RAIL + OUTER_TPU_PAD, V(-OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD, -OUTER_TPU_PAD)))
    tpu_pieces.append(Part.makeBox(RAIL + OUTER_TPU_PAD, RAIL + OUTER_TPU_PAD, OUTER_TPU_PAD + pad_ext, V(-OUTER_TPU_PAD, -OUTER_TPU_PAD, RAIL - OUTER_TPU_PAD)))

    # (c) Embedded T-channel mechanical interlock bars into the 3.00 mm PETG backing walls
    bar_proto = _make_t_anchor_bar(length=28.0, neck_w=1.1, head_w=2.2, neck_d=0.8, head_d=1.0)
    for t_pos in (2.0, 18.0):
        tpu_pieces.append(_orient_shape(bar_proto, V(1, 0, 0), V(0, 1, 0), V(0, 0, 1), V(22.5, t_pos, -OUTER_TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_proto, V(1, 0, 0), V(0, 0, -1), V(0, 1, 0), V(22.5, -OUTER_TPU_PAD, t_pos)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 1, 0), V(-1, 0, 0), V(0, 0, 1), V(t_pos, 22.5, -OUTER_TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 1, 0), V(0, 0, 1), V(1, 0, 0), V(-OUTER_TPU_PAD, 22.5, t_pos)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 0, 1), V(1, 0, 0), V(0, 1, 0), V(t_pos, -OUTER_TPU_PAD, 22.5)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 0, 1), V(0, -1, 0), V(1, 0, 0), V(-OUTER_TPU_PAD, t_pos, 22.5)))

    # (d) Stepped captive TPU thread-grip collars (1.80 mm pad + 0.55 mm flared lock ring -> 2.35 mm deep!)
    for _, _, p, inward, _ in mounts:
        tpu_pieces.append(_cyl(p - inward * pad_ext, inward, 3.30, OUTER_TPU_PAD + 0.25 + pad_ext))
        tpu_pieces.append(_cyl(p + inward * (OUTER_TPU_PAD + 0.15), inward, 3.85, 0.45))

    # (e) TPU-cushioned snap-clip detent linings around the 3 triangular-web clip slots!
    for sc, sn in snap_sites:
        tpu_pieces.append(_make_snap_socket_cut(sc, sn, diag, expand_xy=1.50, include_catch=False))

    # (f) Thick 2.00 mm recessed 95A TPU exterior corner bumper/foot + T-bar locks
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

    # 3. Form-fitting 80/20 20-2020 cruciform rail-end plugs on all 3 stop faces (rigid PETG rooted through TPU pad!)
    for plug_pt, plug_ax in (
        (V(RAIL, RAIL / 2, RAIL / 2), V(1, 0, 0)),
        (V(RAIL / 2, RAIL, RAIL / 2), V(0, 1, 0)),
        (V(RAIL / 2, RAIL / 2, RAIL), V(0, 0, 1)),
    ):
        plug = _make_8020_end_plug(plug_pt, plug_ax, print_up, OUTER_TPU_PAD)
        petg = petg.fuse(plug)
        tpu = tpu.cut(plug)

    # 4. Deeper 3.50 mm form-fitting TPU T-slot alignment keys (45-deg self-supporting on vertical walls!)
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
        # Only clip -Z underside when width (y_d) is vertical; when length (x_d) is vertical,
        # the key's 45-deg c_end ramp already provides an exact 45-deg self-supporting underside!
        if abs(y_d.dot(print_up)) > 0.5:
            k = _clip_underside_45deg(k, orig, z_d, print_up, half_span=KEY_W / 2.0, max_proj=OUTER_KEY_H)
        keys.append(k)
    tpu = tpu.multiFuse(keys).removeSplitter()

    # 5. Cut the 3 stepped snap-detent sockets cleanly through the TPU-lined triangular web pockets
    for sc, sn in snap_sites:
        sock = _make_snap_socket_cut(sc, sn, diag, expand_xy=0.0, include_catch=True)
        petg = petg.cut(sock)
        tpu = tpu.cut(sock)

    # 6. Drill all 6 flush exterior M5 fastener ports (circular TPU grip bore for uniform grip!)
    for _, _, p, inward, _ in mounts:
        petg = petg.cut(_make_teardrop_bore(p - inward * 1.0, inward, PETG_HOLE_R, OUTER_WALL + 3.0, print_up))
        petg = petg.cut(_make_teardrop_bore(p + inward * OUTER_SEAT_TOTAL, inward, CBORE_R, OUTER_WALL + 3.0, print_up))
        tpu = tpu.cut(_cyl(p - inward * 2.0, inward, TPU_GRIP_R, OUTER_WALL + 4.0))
        tpu = tpu.cut(_make_teardrop_bore(p + inward * OUTER_SEAT_TOTAL, inward, CBORE_R, OUTER_WALL + 3.0, print_up))

    assert petg.isValid() and len(petg.Solids) == 1, f"Outer PETG solids={len(petg.Solids)}"
    assert tpu.isValid() and len(tpu.Solids) >= 1 and all(s.isValid() and s.Volume > 0 for s in tpu.Solids)
    assert petg.common(tpu).Volume < 1e-5, f"Outer PETG/TPU overlap: {petg.common(tpu).Volume}"
    return petg, tpu, mounts


def make_inner_corner():
    """Build R069_Inner: balanced symmetric 55 mm internal 3-way corner upgraded with:
      - Continuous 1.50 mm 95A TPU damping coating on all 6 rail-contact faces (with T-channel locks)
      - Captive stepped Ø4.70 mm TPU thread-grip collars on all 6 balanced D=44.5 mm bores
      - Deeper 3.10 mm form-fitting TPU T-slot alignment keys (22..32.5 mm on all 6 faces)
      - Three raised 1.05 mm triangular registration bosses + three compliant PETG notched
        snap-clip fins protruding along (-1, -1, -1) to clip directly into R069_Outer!
    """
    diag = V(-1, -1, -1).normalize()

    # 1. Exact balanced 55 x 55 x 55 mm internal pyramid envelope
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

    # 2. Define continuous 1.50 mm mechanically-interlocked 95A TPU coating on all 6 rail-contact faces!
    pad_ext = 0.05
    L_leg = INNER_SIZE - RAIL + pad_ext
    W_pad = RAIL + INNER_TPU_PAD + pad_ext
    tpu_pieces = [
        # Rail X interior faces (Z=20..21.5, Y=20..21.5)
        Part.makeBox(L_leg, W_pad, INNER_TPU_PAD + pad_ext, V(RAIL - pad_ext, -pad_ext, RAIL - pad_ext)),
        Part.makeBox(L_leg, INNER_TPU_PAD + pad_ext, W_pad, V(RAIL - pad_ext, RAIL - pad_ext, -pad_ext)),
        # Rail Y interior faces (X=20..21.5, Z=20..21.5)
        Part.makeBox(INNER_TPU_PAD + pad_ext, L_leg, W_pad, V(RAIL - pad_ext, RAIL - pad_ext, -pad_ext)),
        Part.makeBox(W_pad, L_leg, INNER_TPU_PAD + pad_ext, V(-pad_ext, RAIL - pad_ext, RAIL - pad_ext)),
        # Rail Z interior faces (Y=20..21.5, X=20..21.5)
        Part.makeBox(W_pad, INNER_TPU_PAD + pad_ext, L_leg, V(-pad_ext, RAIL - pad_ext, RAIL - pad_ext)),
        Part.makeBox(INNER_TPU_PAD + pad_ext, W_pad, L_leg, V(RAIL - pad_ext, -pad_ext, RAIL - pad_ext)),
    ]
    # Embedded T-channel mechanical interlock bars into the PETG pyramid
    bar_proto = _make_t_anchor_bar(length=26.0, neck_w=1.1, head_w=2.2, neck_d=0.9, head_d=1.1)
    for t_pos in (2.2, 17.8):
        tpu_pieces.append(_orient_shape(bar_proto, V(1, 0, 0), V(0, -1, 0), V(0, 0, -1), V(22.5, t_pos, RAIL + INNER_TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_proto, V(1, 0, 0), V(0, 0, 1), V(0, -1, 0), V(22.5, RAIL + INNER_TPU_PAD, t_pos)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 1, 0), V(0, 0, -1), V(-1, 0, 0), V(RAIL + INNER_TPU_PAD, 22.5, t_pos)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 1, 0), V(1, 0, 0), V(0, 0, -1), V(t_pos, 22.5, RAIL + INNER_TPU_PAD)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 0, 1), V(-1, 0, 0), V(0, -1, 0), V(t_pos, RAIL + INNER_TPU_PAD, 22.5)))
        tpu_pieces.append(_orient_shape(bar_proto, V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0), V(RAIL + INNER_TPU_PAD, t_pos, 22.5)))

    # Captive stepped TPU thread-grip collars on all 6 balanced D=44.5 bores
    for _, _, p, inward, _ in mounts:
        tpu_pieces.append(_cyl(p - inward * pad_ext, inward, 3.30, INNER_TPU_PAD + 0.25 + pad_ext))
        tpu_pieces.append(_cyl(p + inward * (INNER_TPU_PAD + 0.15), inward, 3.85, 0.45))

    tpu_zone = tpu_pieces[0].multiFuse(tpu_pieces[1:]).removeSplitter()
    petg = total.cut(tpu_zone).removeSplitter()
    tpu = total.common(tpu_zone).removeSplitter()

    # 3. Add raised 1.00 mm triangular registration bosses + rigid PETG notched snap-clip fins
    #    extruded strictly along (-1, -1, -1) -> 0 deg vertical overhang on print bed AND smooth glide-in!
    boss_h = 1.00
    boss_xy = Part.Face(Part.makePolygon([
        V(22.9, 22.9, 0.35), V(45.1, 22.9, 0.35),
        V(22.9, 45.1, 0.35), V(22.9, 22.9, 0.35),
    ])).extrude(V(-(boss_h + 0.35), -(boss_h + 0.35), -(boss_h + 0.35)))
    boss_yz = boss_xy.copy(); boss_yz.rotate(V(), V(1, 1, 1), 120.0)
    boss_zx = boss_xy.copy(); boss_zx.rotate(V(), V(1, 1, 1), 240.0)
    petg = petg.multiFuse([boss_xy, boss_yz, boss_zx])

    for sc, sn in (
        (V(31.2, 31.2, 0.0), V(0, 0, -1)),
        (V(0.0, 31.2, 31.2), V(-1, 0, 0)),
        (V(31.2, 0.0, 31.2), V(0, -1, 0)),
    ):
        petg = petg.fuse(_make_snap_clip_fin(sc, sn, diag))

    # 4. Deeper 3.20 mm form-fitting TPU T-slot alignment keys on all 6 inner rail-contact faces!
    #    Beveled along the (+1,+1,+1) diagonal assembly axis so they glide straight through the
    #    5.26 mm 80/20 slot lips with ZERO interference AND print vertically at 0 deg overhang!
    keys = []
    for x_d, y_d, z_d, orig in (
        # Rail X: Z=20 face (protrudes -Z), Y=20 face (protrudes -Y)
        (V(1, 0, 0), V(0, -1, 0), V(0, 0, -1), V(INNER_KEY_START, RAIL / 2, RAIL)),
        (V(1, 0, 0), V(0, 0, 1), V(0, -1, 0), V(INNER_KEY_START, RAIL, RAIL / 2)),
        # Rail Y: X=20 face (protrudes -X), Z=20 face (protrudes -Z)
        (V(0, 1, 0), V(0, 0, -1), V(-1, 0, 0), V(RAIL, INNER_KEY_START, RAIL / 2)),
        (V(0, 1, 0), V(1, 0, 0), V(0, 0, -1), V(RAIL / 2, INNER_KEY_START, RAIL)),
        # Rail Z: Y=20 face (protrudes -Y), X=20 face (protrudes -X)
        (V(0, 0, 1), V(-1, 0, 0), V(0, -1, 0), V(RAIL / 2, RAIL, INNER_KEY_START)),
        (V(0, 0, 1), V(0, 1, 0), V(-1, 0, 0), V(RAIL, RAIL / 2, INNER_KEY_START)),
    ):
        bsign = 1.0 if y_d.dot(V(1, 1, 1)) > 0 else -1.0
        kp = _make_inner_diag_slot_key(INNER_KEY_LEN, KEY_W, INNER_KEY_H, embed=0.45, bevel_sign=bsign)
        keys.append(_orient_shape(kp, x_d, y_d, z_d, orig))
    tpu = tpu.multiFuse(keys).removeSplitter()

    # 5. Drill all 6 balanced D=44.5 mm M5 fastener ports (circular TPU grip bore!)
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
    """Full verification against official 80/20 20-2020 & 75-3581 STEP models + snap kinematics."""
    rail_stock = load_rail_2020(80.0)
    rail_z = rail_stock.copy(); rail_z.translate(V(10.0, 10.0, RAIL))
    rail_x = rail_stock.copy(); rail_x.rotate(V(), V(0, 1, 0), 90.0); rail_x.translate(V(RAIL, 10.0, 10.0))
    rail_y = rail_stock.copy(); rail_y.rotate(V(), V(1, 0, 0), -90.0); rail_y.translate(V(10.0, RAIL, 10.0))
    rails = [rail_x, rail_y, rail_z]

    # 1. Zero interference against ALL 3 real 80/20 20-2020 rails (cruciform plugs + 3.3 mm TPU keys!)
    for i, r in enumerate(rails):
        assert outer_petg.common(r).Volume < 1e-5, f"Outer PETG hits real 80/20 rail {i}: {outer_petg.common(r).Volume}"
        assert outer_tpu.common(r).Volume < 1e-5, f"Outer TPU hits real 80/20 rail {i}: {outer_tpu.common(r).Volume}"
        assert inner_petg.common(r).Volume < 1e-5, f"Inner PETG hits real 80/20 rail {i}: {inner_petg.common(r).Volume}"
        assert inner_tpu.common(r).Volume < 1e-5, f"Inner TPU hits real 80/20 rail {i}: {inner_tpu.common(r).Volume}"

    # 2. Verify diagonal snap-insertion of R069_Inner along (1,1,1) clears all 3 real 80/20 rails
    #    AND clears Outer PETG at every sample (only flexing Outer's 95A TPU detent throat during snap!)
    mid_snap_tpu_vol = 0.0
    for gap in (0.0, 0.5, 1.0, 2.0, 3.0, 6.0, 12.0, 25.0, 40.0):
        shift = V(gap, gap, gap)
        ip = inner_petg.copy(); ip.translate(shift)
        it = inner_tpu.copy(); it.translate(shift)
        for i, r in enumerate(rails):
            assert ip.common(r).Volume < 1e-5, f"Inner PETG hits rail {i} at gap={gap}"
            assert it.common(r).Volume < 1e-5, f"Inner TPU hits rail {i} at gap={gap}"
        assert ip.common(outer_petg).Volume < 1e-5, f"Inner PETG hits Outer PETG at gap={gap}: {ip.common(outer_petg).Volume}"
        assert it.common(outer_petg).Volume < 1e-5, f"Inner TPU hits Outer PETG at gap={gap}: {it.common(outer_petg).Volume}"
        assert it.common(outer_tpu).Volume < 1e-5, f"Inner TPU hits Outer TPU at gap={gap}: {it.common(outer_tpu).Volume}"
        if gap == 2.0:
            mid_snap_tpu_vol = ip.common(outer_tpu).Volume

    # 3. Verify seated snap-clip state (gap=0): barbs sit cleanly inside catch recess; mid-snap (gap=2.0) flexes TPU!
    seated_tpu_vol = inner_petg.common(outer_tpu).Volume
    assert seated_tpu_vol < 1.0, f"Seated barb should rest in catch recess without binding: {seated_tpu_vol}"
    assert 2.0 < mid_snap_tpu_vol < 40.0, f"Mid-snap (gap=2mm) TPU detent flex volume out of range: {mid_snap_tpu_vol}"

    # 4. Verify all 12 official 80/20 75-3581 screws & economy T-nuts (6 outer + 6 inner)
    all_tnuts, all_screws = [], []
    for label, petg, tpu, mounts, seat_uncomp, seat_clamped in (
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

    # Zero collisions across all 12 T-nuts & all 12 screws simultaneously!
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
    """Audit real downward-facing air overhangs (> max_overhang_deg from vertical, Z > 0.15 mm)
    using triangulated mesh faces (guaranteed outward normals and on-surface centroids)."""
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
    print(
        f"  Overhang audit [{label}]: total={total_air:.2f} mm^2, non_bore={non_bore_air:.2f} mm^2 "
        f"(> {max_overhang_deg:.0f} deg from vertical)"
    )
    for _, (a_sum, max_ang, sample_c) in sorted(buckets.items(), key=lambda kv: -kv[1][0])[:6]:
        print(f"    - non-bore area={a_sum:.2f} mm^2, max_overhang={max_ang:.1f} deg, near=({sample_c.x:.1f},{sample_c.y:.1f},{sample_c.z:.1f})")
    return {"total_mm2": round(total_air, 2), "non_bore_mm2": round(non_bore_air, 2)}


def orient_inner_for_print(petg: Part.Shape, tpu: Part.Shape) -> tuple[Part.Shape, Part.Shape]:
    """Place R069_Inner flat on its 1,061 mm^2 central triangular bevel (u+v+w=95) at Z=0.
    All 6 rail faces, 6 TPU keys, and 3 notched snap-clip fins point UPWARD!"""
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


def write_combined_u1_3mf(
    out_path: Path,
    in_petg_m: Mesh.Mesh,
    in_tpu_m: Mesh.Mesh,
    out_petg_m: Mesh.Mesh,
    out_tpu_m: Mesh.Mesh,
) -> None:
    """Write a single Snapmaker U1 .3mf plate with GLOBALLY UNIQUE sub-object IDs (1,2,3,4 -> 10,20)."""
    # Local XY centering with Z_min = 0 for each multi-part assembly
    in_xs = [p.x for m in (in_petg_m, in_tpu_m) for p in m.Topology[0]]
    in_ys = [p.y for m in (in_petg_m, in_tpu_m) for p in m.Topology[0]]
    in_zs = [p.z for m in (in_petg_m, in_tpu_m) for p in m.Topology[0]]
    in_cx, in_cy, in_z0 = 0.5 * (min(in_xs) + max(in_xs)), 0.5 * (min(in_ys) + max(in_ys)), min(in_zs)

    out_xs = [p.x for m in (out_petg_m, out_tpu_m) for p in m.Topology[0]]
    out_ys = [p.y for m in (out_petg_m, out_tpu_m) for p in m.Topology[0]]
    out_zs = [p.z for m in (out_petg_m, out_tpu_m) for p in m.Topology[0]]
    out_cx, out_cy, out_z0 = 0.5 * (min(out_xs) + max(out_xs)), 0.5 * (min(out_ys) + max(out_ys)), min(out_zs)

    # Globally unique sub-object IDs:
    #   1 = R069_Inner_PETG (Slot 4: Green PETG)
    #   2 = R069_Inner_TPU95A (Slot 3: Yellow 95A TPU)
    #   3 = R069_Outer_PETG (Slot 4: Green PETG)
    #   4 = R069_Outer_TPU95A (Slot 3: Yellow 95A TPU)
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
        ' <metadata name="Title">R069 Snapping Multi-Material Inner + Outer Corners — Snapmaker U1</metadata>\n'
        ' <resources>\n'
        '  <object id="10" p:UUID="00000010-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
        '   <components>\n'
        '    <component p:path="/3D/Objects/r069_inner_corner.model" objectid="1" '
        'p:UUID="00100001-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '    <component p:path="/3D/Objects/r069_inner_corner.model" objectid="2" '
        'p:UUID="00100002-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '   </components>\n'
        '  </object>\n'
        '  <object id="20" p:UUID="00000020-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
        '   <components>\n'
        '    <component p:path="/3D/Objects/r069_outer_corner.model" objectid="3" '
        'p:UUID="00200003-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '    <component p:path="/3D/Objects/r069_outer_corner.model" objectid="4" '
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
        '    <metadata key="name" value="R069_Inner_Corner_PETG_TPU"/>\n'
        '    <metadata key="extruder" value="4"/>\n'
        + _part_xml(1, "R069_Inner_PETG", 4, 0) + "\n"
        + _part_xml(2, "R069_Inner_TPU95A", 3, 1) + "\n"
        '  </object>\n'
        '  <object id="20">\n'
        '    <metadata key="name" value="R069_Outer_Corner_PETG_TPU"/>\n'
        '    <metadata key="extruder" value="4"/>\n'
        + _part_xml(3, "R069_Outer_PETG", 4, 0) + "\n"
        + _part_xml(4, "R069_Outer_TPU95A", 3, 1) + "\n"
        '  </object>\n'
        '  <plate>\n'
        '    <metadata key="plater_id" value="1"/>\n'
        '    <metadata key="plater_name" value="R069 Snapping Corners U1"/>\n'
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
    # User's exact Snapmaker U1 loaded slots: 1=Red PLA, 2=Black PLA, 3=Yellow TPU, 4=Green PETG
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
    for k in (
        "textured_plate_temp",
        "textured_plate_temp_initial_layer",
        "hot_plate_temp",
        "hot_plate_temp_initial_layer",
    ):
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
        ' <Relationship Target="/3D/Objects/r069_inner_corner.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        ' <Relationship Target="/3D/Objects/r069_outer_corner.model" Id="rel-2" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n'
    )

    with ZipFile(out_path, "w", compression=ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("3D/3dmodel.model", main_model_xml)
        zf.writestr("3D/_rels/3dmodel.model.rels", model_rels)
        zf.writestr("3D/Objects/r069_inner_corner.model", inner_obj_file)
        zf.writestr("3D/Objects/r069_outer_corner.model", outer_obj_file)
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

    # Print orientations:
    # - Outer: bottom wing flat on Z=0
    out_p_bed = outer_petg.copy(); out_p_bed.translate(V(OUTER_WALL, OUTER_WALL, OUTER_WALL))
    out_t_bed = outer_tpu.copy(); out_t_bed.translate(V(OUTER_WALL, OUTER_WALL, OUTER_WALL))
    # - Inner: 1,061 mm^2 central triangle flat on Z=0 (notched snap fins & rail keys point UP!)
    in_p_bed, in_t_bed = orient_inner_for_print(inner_petg, inner_tpu)

    # Automated support-free printability audit for all 4 bodies on the print bed
    outer_bore_axes = [(p + V(OUTER_WALL, OUTER_WALL, OUTER_WALL), inward) for _, _, p, inward, _ in outer_mounts]
    oh_out_petg = audit_air_overhangs(out_p_bed, out_t_bed, "R069_Outer_PETG", outer_bore_axes)
    oh_out_tpu = audit_air_overhangs(out_t_bed, out_p_bed, "R069_Outer_TPU95A", outer_bore_axes)
    oh_in_petg = audit_air_overhangs(in_p_bed, in_t_bed, "R069_Inner_PETG")
    oh_in_tpu = audit_air_overhangs(in_t_bed, in_p_bed, "R069_Inner_TPU95A")
    assert oh_out_tpu["non_bore_mm2"] < 10.0, f"Outer TPU has non-bore unsupported air overhang: {oh_out_tpu}"
    assert oh_in_tpu["non_bore_mm2"] < 5.0, f"Inner TPU has non-bore unsupported air overhang: {oh_in_tpu}"

    out_p_m = _mesh_shape(out_p_bed)
    out_t_m = _mesh_shape(out_t_bed)
    in_p_m = _mesh_shape(in_p_bed)
    in_t_m = _mesh_shape(in_t_bed)

    out_p_m.write((OUT / "r069-outer-petg.stl").as_posix())
    out_t_m.write((OUT / "r069-outer-tpu.stl").as_posix())
    in_p_m.write((OUT / "r069-inner-petg.stl").as_posix())
    in_t_m.write((OUT / "r069-inner-tpu.stl").as_posix())

    plate_3mf = OUT / "r069-enclosure-snapping-corners-u1.3mf"
    write_combined_u1_3mf(plate_3mf, in_p_m, in_t_m, out_p_m, out_t_m)

    # Save native FreeCAD assembled verification document (Inner + Outer + 3 real 80/20 rails + 12 real fasteners)
    asm = App.newDocument("R069SnappingCorners8020")
    asm.addObject("Part::Feature", "Outer_PETG").Shape = outer_petg
    asm.addObject("Part::Feature", "Outer_TPU95A").Shape = outer_tpu
    asm.addObject("Part::Feature", "Inner_PETG").Shape = inner_petg
    asm.addObject("Part::Feature", "Inner_TPU95A").Shape = inner_tpu
    for i, r in enumerate(rails):
        asm.addObject("Part::Feature", f"Rail_8020_2020_{i+1}").Shape = r
    for name, sc in screws:
        asm.addObject("Part::Feature", f"Screw_75_3581_{name}").Shape = sc
    for name, tn in tnuts:
        asm.addObject("Part::Feature", f"TNut_75_3581_{name}").Shape = tn
    asm.recompute()
    fc_asm = OUT / "r069-snapping-corners-assembly.FCStd"
    asm.saveAs(fc_asm.as_posix())
    App.closeDocument(asm.Name)
    with ZipFile(fc_asm) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None

    # Save parts-only FCStd
    parts_doc = App.newDocument("R069SnappingCornersParts")
    parts_doc.addObject("Part::Feature", "Outer_PETG").Shape = out_p_bed
    parts_doc.addObject("Part::Feature", "Outer_TPU95A").Shape = out_t_bed
    parts_doc.addObject("Part::Feature", "Inner_PETG").Shape = in_p_bed
    parts_doc.addObject("Part::Feature", "Inner_TPU95A").Shape = in_t_bed
    parts_doc.recompute()
    fc_parts = OUT / "r069-snapping-corners.FCStd"
    parts_doc.saveAs(fc_parts.as_posix())
    App.closeDocument(parts_doc.Name)
    with ZipFile(fc_parts) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None

    outer_total_vol = outer_petg.Volume + outer_tpu.Volume
    inner_total_vol = inner_petg.Volume + inner_tpu.Volume
    report = {
        "revision": "r069-snapping-multimaterial-corners",
        "reference_cots": ["80/20 20-2020 (official STEP)", "80/20 75-3581 (official STEP)"],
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
        "end_plug_pin_mm": [round(PIN_BASE_R * 2, 2), PIN_LEN],
        "end_plug_4slot_lugs_mm": [FINGER_NECK_W, FINGER_HEAD_W, round(FINGER_R_OUT - FINGER_R_IN, 2), FINGER_LEN],
        "tpu_slot_key_depth_mm": {"outer": OUTER_KEY_H, "inner": INNER_KEY_H},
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
