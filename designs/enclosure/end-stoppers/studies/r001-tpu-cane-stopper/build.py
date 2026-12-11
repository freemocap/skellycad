"""R001 TPU cane-tip end stopper for 80/20 20-2020 aluminum extrusion.

Units: millimeters. Print orientation: base-down at Z=0, support-free.
Geometry validation checks solid integrity, closed meshes, STEP round-trip,
wall thickness, and nominal clearance/interference against the 20-2020 rail.
Physical shove-on force and TPU retention require print testing.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
from pathlib import Path
import traceback
import zipfile

ROOT = Path(__file__).resolve().parents[5]
OUT = ROOT / "generated" / "enclosure" / "r001-tpu-cane-stopper"
OUT.mkdir(parents=True, exist_ok=True)
_FC_HOME = OUT / "freecad-home"
_FC_HOME.mkdir(parents=True, exist_ok=True)
os.environ.setdefault("FREECAD_USER_HOME", str(_FC_HOME))

import FreeCAD as App
import FreeCADGui as Gui
import MeshPart
import Part
from PySide import QtCore, QtWidgets

V = App.Vector

# ---------------------------------------------------------------------------
# Reference 80/20 Inc. 20-2020 extrusion dimensions (mm)
# ---------------------------------------------------------------------------
RAIL_SIZE = 20.00
RAIL_CORNER_R = 1.00
SLOT_MOUTH_W = 5.26
SLOT_LIP_DEPTH = 1.50
SLOT_INNER_W = 11.99
SLOT_WING_DEPTH = 2.90   # 1.50 lip + 1.40 full-width pocket
SLOT_TOTAL_DEPTH = 6.34
CENTER_BORE_D = 4.19

# ---------------------------------------------------------------------------
# TPU cane-tip end stopper parametric dimensions (mm)
# ---------------------------------------------------------------------------
BASE_THICKNESS = 12.0     # Cushioned rubber-like base pad under rail end
SOCKET_DEPTH = 32.0       # Rail insertion depth (~1.26 in)
TOTAL_HEIGHT = BASE_THICKNESS + SOCKET_DEPTH  # 44.0 mm (~1.73 in)

FOOT_WIDTH = 34.0         # Flared cane-tip bumper foot width
FOOT_CORNER_R = 8.0
FOOT_CHAMFER = 1.5        # 45 deg bottom print-bed chamfer
FOOT_STRAIGHT_Z = 6.0     # Full-width bumper belt height
FLARE_END_Z = 18.0        # Smooth taper from bumper foot into sleeve

SLEEVE_WIDTH = 28.4       # ~4.1 mm flat wall thickness around 20.2 pocket
SLEEVE_CORNER_R = 5.2
TOP_RIM_WIDTH = 26.4      # Soft chamfered top lip
TOP_RIM_R = 4.4
TOP_CHAMFER_H = 1.5

# Two subtle cane-tip tactile grip / bumper rings on sleeve exterior (<=45 deg)
RING_PROTRUSION = 0.8
RING_BANDS = [(23.0, 26.2), (32.0, 35.2)]  # (z_flat_start, z_flat_end)

# Socket & TPU retention parameters (tuned for 90A-95A TPU)
POCKET_WIDTH = 20.20      # +0.10 mm/side nominal clearance on flat rail faces
CORNER_FLUTE_OFFSET = 9.75
CORNER_FLUTE_R = 0.85     # >=0.50 mm radial clearance even for sharp 20x20 cut
MOUTH_CHAMFER_H = 2.0
MOUTH_CHAMFER_RADIAL = 1.6

# Four T-slot locating & progressive friction-wedging ribs
RIB_INNER_RADIUS = 7.90   # Penetrates 2.10 mm into 6.34 mm slot (4.24 mm vent)
RIB_WIDTH_TOP = 4.90      # 0.18 mm/side clearance at entry for self-alignment
RIB_WIDTH_BOTTOM = 5.36   # +0.05 mm/side gentle TPU interference at seat
RIB_TOP_Z = TOTAL_HEIGHT - 3.5   # Starts 3.5 mm below top mouth
RIB_LEADIN_H = 3.0        # Tapered nose for smooth shove-in

# Eight vertical rounded friction-grip beads (2 per flat face, flanking T-slot)
BEAD_LATERAL_OFFSET = 6.20
BEAD_RADIUS = 0.90
GRIP_INTERFERENCE_MM = 0.20  # Per side radial compression on 20.00 mm rail
BEAD_PEAK_RADIUS = (RAIL_SIZE / 2.0) - GRIP_INTERFERENCE_MM  # 9.80 mm
BEAD_TOP_Z = TOTAL_HEIGHT - 5.0
BEAD_LEADIN_H = 1.5

# Bottom traction tread grooves (<=1.6 mm wide for clean support-free bridging)
TREAD_DEPTH = 0.60
TREAD_GROOVE_W = 1.60


def rounded_square_wire(z: float, half_w: float, radius: float) -> Part.Wire:
    """Create a CCW 8-edge rounded-square wire at height z with fixed topology."""
    r = min(radius, half_w - 0.1)
    c = half_w - r
    # Corners in CCW order: (+,+), (-,+), (-,-), (+,-)
    # Edges alternate straight segment then 90-deg corner arc so loft topology matches.
    s2 = math.sqrt(0.5)
    p = [
        V(half_w, -c, z),
        V(half_w, c, z),
        V(c + r * s2, c + r * s2, z),
        V(c, half_w, z),
        V(-c, half_w, z),
        V(-c - r * s2, c + r * s2, z),
        V(-half_w, c, z),
        V(-half_w, -c, z),
        V(-c - r * s2, -c - r * s2, z),
        V(-c, -half_w, z),
        V(c, -half_w, z),
        V(c + r * s2, -c - r * s2, z),
    ]
    edges = [
        Part.makeLine(p[0], p[1]),
        Part.Arc(p[1], p[2], p[3]).toShape(),
        Part.makeLine(p[3], p[4]),
        Part.Arc(p[4], p[5], p[6]).toShape(),
        Part.makeLine(p[6], p[7]),
        Part.Arc(p[7], p[8], p[9]).toShape(),
        Part.makeLine(p[9], p[10]),
        Part.Arc(p[10], p[11], p[0]).toShape(),
    ]
    return Part.Wire(edges)


def make_2020_extrusion(length: float, z0: float = 0.0, corner_r: float = RAIL_CORNER_R) -> Part.Shape:
    """Build an accurate nominal 80/20 Inc. 20-2020 extrusion solid along +Z."""
    half = RAIL_SIZE / 2.0
    if corner_r > 0:
        wire = rounded_square_wire(z0, half, corner_r)
        rail = Part.Face(wire).extrude(V(0, 0, length))
    else:
        rail = Part.makeBox(RAIL_SIZE, RAIL_SIZE, length, V(-half, -half, z0))

    # Build one T-slot cutout on the +X face and rotate 4x around Z.
    lip_x = half - SLOT_LIP_DEPTH              # 8.50
    wing_x = half - SLOT_WING_DEPTH            # 7.10
    bottom_x = half - SLOT_TOTAL_DEPTH         # 3.66
    mouth_y = SLOT_MOUTH_W / 2.0               # 2.63
    wing_y = SLOT_INNER_W / 2.0                # 5.995
    bottom_y = wing_y - (wing_x - bottom_x)    # 2.555 (45-deg inner flanks)

    pts = [
        V(half + 0.5, -mouth_y, z0 - 1.0),
        V(lip_x, -mouth_y, z0 - 1.0),
        V(lip_x, -wing_y, z0 - 1.0),
        V(wing_x, -wing_y, z0 - 1.0),
        V(bottom_x, -bottom_y, z0 - 1.0),
        V(bottom_x, bottom_y, z0 - 1.0),
        V(wing_x, wing_y, z0 - 1.0),
        V(lip_x, wing_y, z0 - 1.0),
        V(lip_x, mouth_y, z0 - 1.0),
        V(half + 0.5, mouth_y, z0 - 1.0),
    ]
    slot = Part.Face(Part.makePolygon(pts + [pts[0]])).extrude(V(0, 0, length + 2.0))
    for angle in (0, 90, 180, 270):
        cut = slot.copy()
        cut.rotate(V(), V(0, 0, 1), angle)
        rail = rail.cut(cut)

    bore = Part.makeCylinder(CENTER_BORE_D / 2.0, length + 2.0, V(0, 0, z0 - 1.0), V(0, 0, 1))
    rail = rail.cut(bore).removeSplitter()
    assert rail.isValid() and len(rail.Solids) == 1
    return rail


def make_outer_body() -> Part.Shape:
    """Build the flared cane-tip TPU outer shell with a smooth single-surface waist."""
    # 1. Bottom 45-deg print chamfer & chunky bumper foot belt (Z = 0 .. 6)
    foot_wires = [
        rounded_square_wire(0.0, FOOT_WIDTH / 2.0 - FOOT_CHAMFER, FOOT_CORNER_R - FOOT_CHAMFER),
        rounded_square_wire(FOOT_CHAMFER, FOOT_WIDTH / 2.0, FOOT_CORNER_R),
        rounded_square_wire(FOOT_STRAIGHT_Z, FOOT_WIDTH / 2.0, FOOT_CORNER_R),
    ]
    foot = Part.makeLoft(foot_wires, True, True)

    # 2. Smooth single-surface B-spline waist flare (Z = 6 .. 18), monotone with zero overshoot
    flare_params = [
        (0.00, 0.00),
        (0.22, 0.14),
        (0.50, 0.50),
        (0.78, 0.86),
        (1.00, 1.00),
    ]
    flare_wires = []
    for t, blend in flare_params:
        z = FOOT_STRAIGHT_Z + (FLARE_END_Z - FOOT_STRAIGHT_Z) * t
        hw = (FOOT_WIDTH / 2.0) * (1.0 - blend) + (SLEEVE_WIDTH / 2.0) * blend
        rr = FOOT_CORNER_R * (1.0 - blend) + SLEEVE_CORNER_R * blend
        flare_wires.append(rounded_square_wire(z, hw, rr))
    flare = Part.makeLoft(flare_wires, True, False)

    # 3. Upper sleeve with two 45-deg tactile rubber bumper / grip rings (Z = 18 .. 44)
    shw = SLEEVE_WIDTH / 2.0
    sr = SLEEVE_CORNER_R
    sleeve_stations = [(FLARE_END_Z, shw, sr)]
    for z_start, z_end in RING_BANDS:
        sleeve_stations.append((z_start - RING_PROTRUSION, shw, sr))
        sleeve_stations.append((z_start, shw + RING_PROTRUSION, sr + RING_PROTRUSION))
        sleeve_stations.append((z_end, shw + RING_PROTRUSION, sr + RING_PROTRUSION))
        sleeve_stations.append((z_end + RING_PROTRUSION, shw, sr))
    sleeve_stations.append((TOTAL_HEIGHT - TOP_CHAMFER_H, shw, sr))
    sleeve_stations.append((TOTAL_HEIGHT, TOP_RIM_WIDTH / 2.0, TOP_RIM_R))
    sleeve = Part.makeLoft([rounded_square_wire(z, hw, rr) for z, hw, rr in sleeve_stations], True, True)

    solid = foot.fuse(flare).fuse(sleeve).removeSplitter()
    assert solid.isValid() and len(solid.Solids) == 1
    return solid


def make_t_slot_rib(z_bottom: float, z_top: float, w_bottom: float, w_top: float) -> Part.Shape:
    """Create one tapered T-slot locating/gripping rib on the +X pocket wall."""
    # Wall anchor extends +1.2 mm into the solid TPU sleeve for clean boolean union.
    x_outer = (POCKET_WIDTH / 2.0) + 1.2
    x_inner = RIB_INNER_RADIUS
    z_ramp_start = z_top - RIB_LEADIN_H

    def rib_wire(z: float, half_w: float, x_in: float) -> Part.Wire:
        ch = min(0.45, max(0.15, (x_outer - x_in) * 0.25))
        pts = [
            V(x_outer, -half_w, z),
            V(x_in + ch, -half_w, z),
            V(x_in, -(half_w - ch), z),
            V(x_in, (half_w - ch), z),
            V(x_in + ch, half_w, z),
            V(x_outer, half_w, z),
        ]
        return Part.makePolygon(pts + [pts[0]])

    w0 = rib_wire(z_bottom, w_bottom / 2.0, x_inner)
    w1 = rib_wire(z_ramp_start, w_top / 2.0, x_inner)
    # Tapered lead-in nose pulls back flush into pocket wall at z_top
    w2 = rib_wire(z_top, (w_top - 0.6) / 2.0, (POCKET_WIDTH / 2.0) + 0.05)

    rib = Part.makeLoft([w0, w1, w2], True, True).removeSplitter()
    assert rib.isValid() and len(rib.Solids) == 1
    return rib


def make_grip_bead(z_bottom: float, z_top: float, y_center: float) -> Part.Shape:
    """Create one vertical rounded friction-grip bead on the +X pocket wall."""
    cx = BEAD_PEAK_RADIUS + BEAD_RADIUS  # 10.70 mm (protrudes 0.30 mm past 10.10 wall)
    z_ramp = z_top - BEAD_LEADIN_H
    body = Part.makeCylinder(BEAD_RADIUS, z_ramp - z_bottom, V(cx, y_center, z_bottom), V(0, 0, 1))
    # Smooth conical top lead-in that retracts inside the wall above z_ramp
    cone = Part.makeCone(BEAD_RADIUS, 0.20, BEAD_LEADIN_H, V(cx, y_center, z_ramp), V(0, 0, 1))
    # Tie cleanly into the outer wall so there is no sliver gap
    backing = Part.makeBox(1.5, BEAD_RADIUS * 1.8, z_ramp - z_bottom, V(cx, y_center - BEAD_RADIUS * 0.9, z_bottom))
    bead = body.fuse(cone).fuse(backing).removeSplitter()
    return bead


def add_bottom_tread(shape: Part.Shape) -> Part.Shape:
    """Cut shallow support-free traction grooves into the Z=0 bumper face."""
    # Four parallel crisscross grooves (waffle pattern) inset cleanly from bottom chamfer
    span = FOOT_WIDTH - 2.0 * FOOT_CHAMFER - 4.0  # 27.0 mm
    offsets = (-5.5, 0.0, 5.5)
    grooves = []
    for off in offsets:
        grooves.append(Part.makeBox(span, TREAD_GROOVE_W, TREAD_DEPTH + 0.2,
                                    V(-span / 2.0, off - TREAD_GROOVE_W / 2.0, -0.2)))
        grooves.append(Part.makeBox(TREAD_GROOVE_W, span, TREAD_DEPTH + 0.2,
                                    V(off - TREAD_GROOVE_W / 2.0, -span / 2.0, -0.2)))
    tread_cut = grooves[0].multiFuse(grooves[1:])
    # Clip grooves to an inset rounded square so grooves terminate cleanly inside the foot
    clip_wire = rounded_square_wire(-0.5, FOOT_WIDTH / 2.0 - FOOT_CHAMFER - 1.5, FOOT_CORNER_R - FOOT_CHAMFER - 1.0)
    clip = Part.Face(clip_wire).extrude(V(0, 0, TREAD_DEPTH + 1.0))
    tread_cut = tread_cut.common(clip)
    return shape.cut(tread_cut).removeSplitter()


def make_stopper() -> Part.Shape:
    """Assemble the complete TPU cane-tip 2020 end stopper solid."""
    body = make_outer_body()

    # Main square rail socket cavity (Z = BASE_THICKNESS .. TOTAL_HEIGHT)
    hp = POCKET_WIDTH / 2.0
    pocket = Part.makeBox(POCKET_WIDTH, POCKET_WIDTH, SOCKET_DEPTH + 1.0,
                          V(-hp, -hp, BASE_THICKNESS))

    # Four corner relief flutes (clears sharp or burred aluminum corners)
    for sx in (-1, 1):
        for sy in (-1, 1):
            flute = Part.makeCylinder(
                CORNER_FLUTE_R, SOCKET_DEPTH + 1.0,
                V(sx * CORNER_FLUTE_OFFSET, sy * CORNER_FLUTE_OFFSET, BASE_THICKNESS),
                V(0, 0, 1),
            )
            pocket = pocket.fuse(flute)

    # Top entry funnel chamfer for effortless rail insertion
    w_bot = rounded_square_wire(TOTAL_HEIGHT - MOUTH_CHAMFER_H, hp, 0.6)
    w_top = rounded_square_wire(TOTAL_HEIGHT + 0.5, hp + MOUTH_CHAMFER_RADIAL * 1.25, 1.4)
    funnel = Part.makeLoft([w_bot, w_top], True, True)
    pocket = pocket.fuse(funnel)

    shell = body.cut(pocket).removeSplitter()

    # Fuse 4 tapered T-slot ribs and 8 vertical friction-grip beads into socket walls
    additions = []
    rib_base = make_t_slot_rib(BASE_THICKNESS - 0.5, RIB_TOP_Z, RIB_WIDTH_BOTTOM, RIB_WIDTH_TOP)
    bead_pos = make_grip_bead(BASE_THICKNESS - 0.5, BEAD_TOP_Z, BEAD_LATERAL_OFFSET)
    bead_neg = make_grip_bead(BASE_THICKNESS - 0.5, BEAD_TOP_Z, -BEAD_LATERAL_OFFSET)
    for angle in (0, 90, 180, 270):
        for proto in (rib_base, bead_pos, bead_neg):
            part = proto.copy()
            part.rotate(V(), V(0, 0, 1), angle)
            additions.append(part)

    stopper = shell.multiFuse(additions).removeSplitter()

    # Trim any tiny overhang below Z=0 and cut bottom traction tread
    stopper = stopper.common(Part.makeBox(100, 100, TOTAL_HEIGHT + 1.0, V(-50, -50, 0.0)))
    stopper = add_bottom_tread(stopper)

    assert stopper.isValid() and len(stopper.Solids) == 1 and stopper.Volume > 0
    return stopper


def make_fit_ring(height: float = 14.0) -> Part.Shape:
    """Create a 14 mm open fit-test collar with the exact socket & retention geometry."""
    shw = SLEEVE_WIDTH / 2.0
    sr = SLEEVE_CORNER_R
    # Outer sleeve ring with clean bottom and top chamfers
    wires = [
        rounded_square_wire(0.0, shw - 0.8, sr - 0.8),
        rounded_square_wire(0.8, shw, sr),
        rounded_square_wire(height - 0.8, shw, sr),
        rounded_square_wire(height, shw - 0.8, sr - 0.8),
    ]
    ring = Part.makeLoft(wires, True, True)

    hp = POCKET_WIDTH / 2.0
    pocket = Part.makeBox(POCKET_WIDTH, POCKET_WIDTH, height + 2.0, V(-hp, -hp, -1.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            pocket = pocket.fuse(
                Part.makeCylinder(
                    CORNER_FLUTE_R, height + 2.0,
                    V(sx * CORNER_FLUTE_OFFSET, sy * CORNER_FLUTE_OFFSET, -1.0),
                    V(0, 0, 1),
                )
            )
    # Top funnel chamfer
    w_bot = rounded_square_wire(height - 1.6, hp, 0.6)
    w_top = rounded_square_wire(height + 0.5, hp + 1.5, 1.2)
    pocket = pocket.fuse(Part.makeLoft([w_bot, w_top], True, True))
    ring = ring.cut(pocket).removeSplitter()

    # Exact retention features matching the mid-to-seated section of the stopper
    additions = []
    rib = make_t_slot_rib(-0.5, height - 1.8, RIB_WIDTH_BOTTOM, 5.15)
    b1 = make_grip_bead(-0.5, height - 2.0, BEAD_LATERAL_OFFSET)
    b2 = make_grip_bead(-0.5, height - 2.0, -BEAD_LATERAL_OFFSET)
    for angle in (0, 90, 180, 270):
        for proto in (rib, b1, b2):
            p = proto.copy()
            p.rotate(V(), V(0, 0, 1), angle)
            additions.append(p)
    ring = ring.multiFuse(additions)
    ring = ring.common(Part.makeBox(100, 100, height, V(-50, -50, 0.0))).removeSplitter()
    assert ring.isValid() and len(ring.Solids) == 1
    return ring


def verify_geometry(stopper: Part.Shape, fit_ring: Part.Shape) -> dict:
    """Run quantitative clearance, wall-thickness, interference, and export checks."""
    rail = make_2020_extrusion(120.0, z0=BASE_THICKNESS)
    sharp_rail = make_2020_extrusion(120.0, z0=BASE_THICKNESS, corner_r=0.0)

    # 1. Verify the rail seats flat at Z = BASE_THICKNESS (no bottom collision below Z=12)
    below_seat = stopper.common(Part.makeBox(25, 25, BASE_THICKNESS, V(-12.5, -12.5, 0.0)))
    assert abs(below_seat.BoundBox.ZMax - BASE_THICKNESS) < 1e-4

    # 2. Measure total intentional TPU grip interference volume (beads + tapered rib tips)
    interference = stopper.common(rail)
    interference_vol = interference.Volume

    # Verify interference ONLY occurs inside the intended grip zones (beads & T-slot rib edges),
    # NEVER at the 4 corners (even against a completely sharp 20x20 rail!).
    corner_box = Part.makeBox(3.5, 3.5, SOCKET_DEPTH, V(7.5, 7.5, BASE_THICKNESS + 0.1))
    corner_inter = stopper.common(sharp_rail).common(corner_box).Volume
    assert corner_inter < 1e-6, f"Unexpected corner interference: {corner_inter}"

    # Verify radial bead compression depth at mid-socket Z = 25 mm
    slice_z = 25.0
    slab = Part.makeBox(40, 40, 1.0, V(-20, -20, slice_z - 0.5))
    bead_zone = Part.makeBox(4, 3, 1.0, V(8.5, BEAD_LATERAL_OFFSET - 1.5, slice_z - 0.5))
    bead_cut = stopper.common(rail).common(bead_zone)
    assert bead_cut.Volume > 0, "Expected intentional TPU grip bead interference"
    measured_bead_comp = 10.0 - bead_cut.BoundBox.XMin
    assert abs(measured_bead_comp - GRIP_INTERFERENCE_MM) < 0.015, measured_bead_comp

    # Verify nominal flat wall clearance away from grip beads (at Y = 8.4 mm)
    flat_probe = Part.makeBox(4, 1.0, 1.0, V(8.5, 8.0, slice_z - 0.5))
    flat_part = stopper.common(flat_probe)
    measured_flat_clearance = flat_part.BoundBox.XMin - 10.0
    assert abs(measured_flat_clearance - 0.10) < 0.015, measured_flat_clearance

    # Verify T-slot rib engagement depth inside the +X slot at Z = 25 mm
    rib_probe = Part.makeBox(5.0, 6.0, 1.0, V(6.0, -3.0, slice_z - 0.5))
    rib_slice = stopper.common(rib_probe)
    measured_rib_inner_x = rib_slice.BoundBox.XMin
    assert abs(measured_rib_inner_x - RIB_INNER_RADIUS) < 0.015, measured_rib_inner_x
    vent_clearance_mm = measured_rib_inner_x - (RAIL_SIZE / 2.0 - SLOT_TOTAL_DEPTH)
    assert vent_clearance_mm > 4.0, vent_clearance_mm

    # Verify minimum wall thickness at sleeve mid-height (flat and diagonal)
    sleeve_slab = stopper.common(Part.makeBox(40, 40, 0.5, V(-20, -20, 29.0)))
    sleeve_bb = sleeve_slab.BoundBox
    flat_wall_mm = (sleeve_bb.XMax - (POCKET_WIDTH / 2.0))
    assert flat_wall_mm >= 4.0, flat_wall_mm

    # Diagonal corner wall thickness at Z = 29 mm (outer corner radius minus corner flute)
    outer_diag_r = (SLEEVE_WIDTH / 2.0 - SLEEVE_CORNER_R) * math.sqrt(2.0) + SLEEVE_CORNER_R
    inner_flute_diag_r = CORNER_FLUTE_OFFSET * math.sqrt(2.0) + CORNER_FLUTE_R
    min_corner_wall_mm = outer_diag_r - inner_flute_diag_r
    assert min_corner_wall_mm >= 3.2, min_corner_wall_mm

    # Verify overall bounding box (use tight optimalBoundingBox for lofted faces)
    bb = stopper.optimalBoundingBox()
    assert abs(bb.ZMin) < 1e-3 and abs(bb.ZMax - TOTAL_HEIGHT) < 1e-3, (bb.ZMin, bb.ZMax)
    assert abs(bb.XLength - FOOT_WIDTH) < 1e-2 and abs(bb.YLength - FOOT_WIDTH) < 1e-2, (bb.XLength, bb.YLength)

    # Export STEP + round-trip volume check
    step_path = OUT / "r001-tpu-2020-end-stopper.step"
    stopper.exportStep(str(step_path))
    step_read = Part.read(str(step_path))
    assert step_read.isValid() and len(step_read.Solids) == 1
    assert abs(step_read.Volume - stopper.Volume) < stopper.Volume * 1e-5

    # Export watertight STL meshes
    exports = []
    for basename, shape in (
        ("r001-tpu-2020-end-stopper", stopper),
        ("r001-tpu-2020-fit-ring", fit_ring),
    ):
        mesh = MeshPart.meshFromShape(
            Shape=shape, LinearDeflection=0.03, AngularDeflection=0.10, Relative=False
        )
        assert mesh.isSolid() and mesh.CountFacets > 0, basename
        stl_path = OUT / f"{basename}.stl"
        mesh.write(str(stl_path))
        exports.append({
            "file": stl_path.name,
            "sha256": hashlib.sha256(stl_path.read_bytes()).hexdigest(),
            "watertight_solid": True,
            "facets": int(mesh.CountFacets),
            "volume_cm3": round(shape.Volume / 1000.0, 3),
            "est_mass_g_tpu_solid": round((shape.Volume / 1000.0) * 1.21, 1),
            "est_mass_g_tpu_20pct_infill": round((shape.Volume / 1000.0) * 1.21 * 0.62, 1),
        })

    return {
        "status": "pass",
        "units": "mm",
        "mating_extrusion": "80/20 Inc. 20-2020 (20.00 x 20.00 mm, 5.26 mm T-slot mouth, 4.19 mm center bore)",
        "overall_height_mm": round(bb.ZLength, 2),
        "overall_height_in": round(bb.ZLength / 25.4, 2),
        "foot_width_mm": round(bb.XLength, 2),
        "sleeve_width_mm": SLEEVE_WIDTH,
        "base_cushion_mm": BASE_THICKNESS,
        "socket_depth_mm": SOCKET_DEPTH,
        "flat_wall_mm": round(flat_wall_mm, 2),
        "min_corner_wall_mm": round(min_corner_wall_mm, 2),
        "nominal_flat_clearance_per_side_mm": round(measured_flat_clearance, 3),
        "grip_bead_compression_per_side_mm": round(measured_bead_comp, 3),
        "t_slot_rib_width_entry_to_seat_mm": [RIB_WIDTH_TOP, RIB_WIDTH_BOTTOM],
        "t_slot_rib_penetration_mm": round(RAIL_SIZE / 2.0 - measured_rib_inner_x, 2),
        "t_slot_air_vent_clearance_mm": round(vent_clearance_mm, 2),
        "sharp_corner_interference_mm3": round(corner_inter, 6),
        "intentional_tpu_grip_overlap_mm3": round(interference_vol, 2),
        "step_roundtrip_valid": True,
        "exports": exports,
    }


def add_obj(doc, name: str, shape: Part.Shape, color: tuple[float, float, float], transparency: int = 0):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.ViewObject.ShapeColor = color
    obj.ViewObject.LineColor = (0.15, 0.15, 0.15)
    obj.ViewObject.LineWidth = 1.0
    obj.ViewObject.Transparency = transparency
    return obj


def set_view_and_capture(view, direction: tuple[float, float, float], up: tuple[float, float, float],
                         out_png: Path, width: int = 1200, height: int = 900) -> None:
    d = V(*direction)
    d.normalize()
    u = V(*up)
    u.normalize()
    # Camera looks along -d (from +direction toward origin)
    right = u.cross(d)
    if right.Length < 1e-6:
        right = V(1, 0, 0)
    right.normalize()
    true_up = d.cross(right)
    true_up.normalize()
    rot = App.Rotation(right, true_up, d, "XYZ")
    view.setCameraOrientation(rot.Q)
    view.fitAll()
    Gui.updateGui()
    view.saveImage(str(out_png), width, height, "White")


def save_and_verify_fcstd(doc, path: Path) -> str:
    doc.recompute()
    doc.saveAs(str(path))
    with zipfile.ZipFile(path) as zf:
        assert zf.testzip() is None and "Document.xml" in zf.namelist(), path
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build() -> None:
    stopper = make_stopper()
    fit_ring = make_fit_ring()
    report = verify_geometry(stopper, fit_ring)

    # Colors: charcoal-teal rubber TPU + anodized silver aluminum
    TPU_COLOR = (0.16, 0.45, 0.52)
    TPU_CUT_COLOR = (0.12, 0.36, 0.42)
    RING_COLOR = (0.20, 0.56, 0.62)
    ALU_COLOR = (0.76, 0.79, 0.82)

    # 1. Native single-part + fit-ring document & hero renders
    doc = App.newDocument("TpuEndStopperR001")
    stopper_obj = add_obj(doc, "Tpu2020EndStopper", stopper, TPU_COLOR)
    for prop, val in (
        ("TotalHeight", TOTAL_HEIGHT),
        ("BaseCushionThickness", BASE_THICKNESS),
        ("SocketDepth", SOCKET_DEPTH),
        ("FootWidth", FOOT_WIDTH),
        ("SleeveWidth", SLEEVE_WIDTH),
        ("PocketWidth", POCKET_WIDTH),
    ):
        stopper_obj.addProperty("App::PropertyLength", prop, "Dimensions")
        setattr(stopper_obj, prop, val)

    ring_shifted = fit_ring.copy()
    ring_shifted.translate(V(48.0, 0.0, 0.0))
    ring_obj = add_obj(doc, "FitCheckRing", ring_shifted, RING_COLOR)
    doc.recompute()
    Gui.activateWorkbench("PartWorkbench")
    Gui.updateGui()
    gdoc = Gui.getDocument(doc.Name)
    view = gdoc.activeView()
    view.setCameraType("Orthographic")

    # Hero 3/4 view (stopper + fit ring side by side)
    set_view_and_capture(view, (1.0, -1.25, 0.85), (0, 0, 1), OUT / "hero-stopper-and-ring.png")

    # Solo stopper views (top-into-socket view and bottom tread view)
    ring_obj.Visibility = False
    set_view_and_capture(view, (0.85, -1.05, 1.35), (0, 0, 1), OUT / "socket-detail.png")
    set_view_and_capture(view, (0.75, -1.0, -1.15), (0, 0, 1), OUT / "bottom-tread.png")
    ring_obj.Visibility = True
    set_view_and_capture(view, (1.0, -1.25, 0.85), (0, 0, 1), OUT / "hero-stopper-and-ring.png")

    fcstd_part = OUT / "r001-tpu-2020-end-stopper.FCStd"
    part_sha = save_and_verify_fcstd(doc, fcstd_part)
    App.closeDocument(doc.Name)

    # 2. Assembled rail-with-both-ends + cutaway cross-section review document
    doc_asm = App.newDocument("TpuEndStopperAssemblyR001")
    rail_len = 160.0
    rail_shape = make_2020_extrusion(rail_len, z0=0.0)
    # Orient rail along X so "both ends" reads horizontally like a finished baton/bar
    rail_horiz = rail_shape.copy()
    rail_horiz.rotate(V(), V(0, 1, 0), 90)
    rail_horiz.translate(V(-rail_len / 2.0, 0, 0))

    # Left stopper seated on x = -rail_len/2 (extends outward to -rail_len/2 - BASE_THICKNESS)
    left_boot = stopper.copy()
    left_boot.rotate(V(), V(0, 1, 0), 90)
    left_boot.translate(V(-rail_len / 2.0 - BASE_THICKNESS, 0, 0))

    # Right stopper seated on x = +rail_len/2
    right_boot = stopper.copy()
    right_boot.rotate(V(), V(0, 1, 0), -90)
    right_boot.translate(V(rail_len / 2.0 + BASE_THICKNESS, 0, 0))

    add_obj(doc_asm, "Aluminum2020Rail_160mm", rail_horiz, ALU_COLOR)
    add_obj(doc_asm, "TpuStopperLeft", left_boot, TPU_COLOR)
    add_obj(doc_asm, "TpuStopperRight", right_boot, TPU_COLOR)
    doc_asm.recompute()
    Gui.updateGui()
    view = Gui.getDocument(doc_asm.Name).activeView()
    view.setCameraType("Orthographic")
    set_view_and_capture(view, (0.40, -1.35, 0.55), (0, 0, 1), OUT / "assembled-both-ends.png", 1400, 620)

    fcstd_asm = OUT / "r001-tpu-2020-assembly.FCStd"
    asm_sha = save_and_verify_fcstd(doc_asm, fcstd_asm)
    App.closeDocument(doc_asm.Name)

    # Export exact 2D cross-section contours (Z=25 mm horizontal, Y=0 vertical) for plotting
    rail_for_slice = make_2020_extrusion(70.0, z0=BASE_THICKNESS)
    def wires_to_xy(wires):
        out = []
        for w in wires:
            pts = [[round(p.x, 4), round(p.y, 4)] for p in w.discretize(Deflection=0.02)]
            if pts and pts[0] != pts[-1]:
                pts.append(pts[0])
            out.append(pts)
        return out
    def wires_to_xz(wires):
        out = []
        for w in wires:
            pts = [[round(p.x, 4), round(p.z, 4)] for p in w.discretize(Deflection=0.02)]
            if pts and pts[0] != pts[-1]:
                pts.append(pts[0])
            out.append(pts)
        return out
    sections = {
        "z25_stopper": wires_to_xy(stopper.slice(V(0, 0, 1), 25.0)),
        "z25_rail": wires_to_xy(rail_for_slice.slice(V(0, 0, 1), 25.0)),
        "y0_stopper": wires_to_xz(stopper.slice(V(0, 1, 0), 0.0)),
        "y0_rail": wires_to_xz(rail_for_slice.slice(V(0, 1, 0), 0.0)),
    }
    (OUT / "sections.json").write_text(json.dumps(sections) + "\n", encoding="utf-8")

    # 3. Half cross-section cutaway showing 2020 rail seated inside the TPU boot
    doc_cut = App.newDocument("TpuEndStopperCutawayR001")
    rail_vert = make_2020_extrusion(68.0, z0=BASE_THICKNESS)
    # Cut away the -Y half of the TPU stopper (keep Y >= 0) while leaving full rail visible
    half_box = Part.makeBox(100, 50, 120, V(-50, 0, -5))
    stopper_half = stopper.common(half_box)
    # Also cut a partial cutaway through the rail front (keep Y >= -2) or leave full rail?
    # Keeping rail full on +Y and cutaway stopper at Y=0 shows socket wall, base cushion,
    # and T-slot rib engagement cleanly! Let's also make a pure mid-plane cutaway of both.
    stopper_half_y = stopper.common(Part.makeBox(100, 50, 120, V(-50, 0.0, -5)))
    rail_half_y = rail_vert.common(Part.makeBox(100, 50, 120, V(-50, 0.0, -5)))
    add_obj(doc_cut, "TpuStopperCutaway", stopper_half_y, TPU_CUT_COLOR)
    add_obj(doc_cut, "Aluminum2020Cutaway", rail_half_y, ALU_COLOR)
    doc_cut.recompute()
    Gui.updateGui()
    view = Gui.getDocument(doc_cut.Name).activeView()
    view.setCameraType("Orthographic")
    set_view_and_capture(view, (0.28, -1.0, 0.35), (0, 0, 1), OUT / "cutaway-section.png", 1200, 950)
    App.closeDocument(doc_cut.Name)

    # Reopen native documents to confirm valid shapes after save
    for fpath in (fcstd_part, fcstd_asm):
        chk = App.openDocument(str(fpath))
        assert all(o.Shape.isValid() for o in chk.Objects if hasattr(o, "Shape"))
        App.closeDocument(chk.Name)

    report["native_sha256"] = {
        fcstd_part.name: part_sha,
        fcstd_asm.name: asm_sha,
    }
    report["zip_and_reopen_valid"] = True
    report["task_documents_closed"] = True
    report["scope"] = (
        "Geometric validation against nominal 80/20 Inc. 20-2020 extrusion envelope "
        "(20.00 x 20.00 mm, 5.26 mm T-slot mouth). Physical shove-on force, retention "
        "strength, and TPU printer tolerances require printing the fit-check ring first."
    )
    (OUT / "validation.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (OUT / "error.txt").unlink(missing_ok=True)
    print(json.dumps(report, indent=2), flush=True)


def run() -> None:
    code = 1
    try:
        build()
        code = 0
    except Exception:
        (OUT / "error.txt").write_text(traceback.format_exc(), encoding="utf-8")
        traceback.print_exc()
    finally:
        for name in list(App.listDocuments()):
            App.closeDocument(name)
        os._exit(code)


if __name__ == "__main__":
    Gui.showMainWindow()
    Gui.getMainWindow().hide()
    app = QtWidgets.QApplication.instance()
    app.setQuitOnLastWindowClosed(False)
    QtCore.QTimer.singleShot(0, run)
    app.exec()
