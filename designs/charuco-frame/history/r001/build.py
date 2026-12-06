"""Build the R001 demo assembly for the FreeMoCap ChArUco board edge frame.

Design goals:
- Fits a nominal 24" x 18" (609.6 x 457.2 mm), 4.0 mm thick corrugated plastic
  (Coroplast) ChArUco calibration board.
- Designed for a Snapmaker U1 (270 x 270 x 270 mm, 4-head toolchanger):
  - Rigid PETG outer U-channel (printed flat spine-down, support-free)
  - Co-printed captive 95A TPU inner U-liner with twin 45-deg grip beads
    (absorbs +-0.3 mm board thickness variation without flexing rigid PETG lips)
  - 45-deg anti-shadow inner bezel lip (8.2 mm board face overlap) to keep
    ChArUco squares and quiet zone unobstructed
  - Glue-free, flush, split-flexure snap-bowtie spine joiners (printed flat,
    100% support-free, captive undercut retention)
  - 4 identical 90-deg mitered corner caps (support-free when printed at 45 deg
    on the outer chamfered corner facet)

Outputs go under generated/charuco-frame/r001/.
"""

from __future__ import annotations

import hashlib
import json
import math
import sys
import zipfile
from pathlib import Path

import FreeCAD as App
import Part

ROOT = Path(__file__).resolve().parents[3]
GEN = ROOT / "generated" / "charuco-frame" / "r001"

# ---------------------------------------------------------------------------
# Parametric dimensions (all in mm)
# ---------------------------------------------------------------------------
BOARD_W = 609.6          # 24 in nominal ChArUco board width
BOARD_H = 457.2          # 18 in nominal ChArUco board height
BOARD_T = 4.0            # 4 mm nominal Coroplast thickness
CALIB_MARGIN = 15.0      # visual reference margin for inner calibration zone

# Cross-section profile (local rail coords: X=length, Y=thickness, Z=radial)
# Z = 0.0 is outer spine; Z = +14.0 is rim tip; board sits at Z >= 5.8
RIGID_SLOT_HALF = 2.8    # 5.6 mm rigid PETG opening
CHEEK_WALL = 3.0         # rigid PETG cheek wall thickness
OUTER_HALF = RIGID_SLOT_HALF + CHEEK_WALL  # 5.8 mm -> 11.6 mm total thickness
SPINE_H = 5.0            # outer spine (z=0) to PETG slot floor (z=5.0)
TPU_FLOOR_T = 0.8        # TPU cushion floor (z=5.0 .. 5.8)
BOARD_SEAT_Z = SPINE_H + TPU_FLOOR_T       # 5.8 mm
SLOT_DEPTH = 9.0         # PETG slot floor (5.0) to rim tip (14.0)
TOTAL_H = SPINE_H + SLOT_DEPTH             # 14.0 mm -> covers 8.2 mm of board

# PETG chamfers & TPU dovetail channel
CHAMFER_SPINE = 2.0      # outer spine chamfer (45 deg)
CHAMFER_OUTER_RIM = 0.8  # outer rim bevel
CHAMFER_INNER_RIM = 1.4  # inner anti-shadow lead-in bevel
TPU_POCKET_HALF = 3.6    # TPU anchor back wall (2.2 mm PETG behind it)
TPU_SHOULDER_Z0 = 10.4   # top of vertical anchor back wall
TPU_SHOULDER_Z1 = 11.2   # 45-deg captive shoulder back to y=2.8
TPU_BASE_HALF = 2.4      # TPU nominal inner wall (4.8 mm clear between beads)
TPU_BEAD_HALF = 1.7      # TPU bead crest (3.4 mm gap -> 0.3 mm grip/side on 4 mm)

# Segmentation for Snapmaker U1 (270 x 270 x 270 mm)
CORNER_BOARD_LEG = 54.8  # board edge length covered by each corner arm
# Remaining straight runs:
#   Long side:  609.6 - 2 * 54.8 = 500.0 mm -> 2 x 250.0 mm rails
#   Short side: 457.2 - 2 * 54.8 = 347.6 mm -> 2 x 173.8 mm rails
LONG_RAIL_LEN = (BOARD_W - 2.0 * CORNER_BOARD_LEG) / 2.0   # 250.0 mm
SHORT_RAIL_LEN = (BOARD_H - 2.0 * CORNER_BOARD_LEG) / 2.0  # 173.8 mm
SEAM_GAP = 0.2           # axial clearance total per seam (0.1 mm per end)

# Corner outer nose chamfer (in corner board-frame where board corner=(0,0))
# Unchamfered outer spine corner is (-BOARD_SEAT_Z, -BOARD_SEAT_Z) = (-5.8, -5.8)
CORNER_NOSE_SUM = -6.5   # keeps x + y >= -6.5 -> ~7.2 mm flat chamfer facet

# Spine snap-bowtie pocket (per rail end, x in [0, POCKET_LEN])
POCKET_LEN = 18.0
POCKET_NECK_X = 5.0
POCKET_FLARE_X = 8.0
POCKET_NECK_Y = 2.45
POCKET_MOUTH_Y = 3.20    # narrow retaining lip at z=0..0.8
POCKET_CHAMBER_Y = 3.70  # captive chamber at z=1.3..3.2 (0.50 mm/side undercut)
POCKET_LIP_Z = 0.80
POCKET_RAMP_Z = 1.30
POCKET_ROOF_Z = 3.20     # leaves 1.8 mm solid PETG under z=5.0 floor

# Separate Snap Joiner Clip (spanning x in [-CLIP_HALF_LEN, +CLIP_HALF_LEN])
CLIP_CLEAR = 0.15
CLIP_HALF_LEN = POCKET_LEN - 0.30          # 17.7 mm (35.4 mm total)
CLIP_NECK_Y = POCKET_NECK_Y - CLIP_CLEAR   # 2.30 mm
CLIP_TAIL_Y = POCKET_MOUTH_Y - CLIP_CLEAR  # 3.05 mm
CLIP_BARB_Y = POCKET_CHAMBER_Y - CLIP_CLEAR  # 3.55 mm
CLIP_SLIT_HALF = 0.95    # 1.9 mm flexure slit width
CLIP_BRIDGE_X = 3.0      # solid central bridge half-length
CLIP_Z0 = 0.05
CLIP_Z_LIP = 0.85
CLIP_Z_RAMP = 1.35
CLIP_Z_CHAMFER = 2.65
CLIP_Z_TOP = POCKET_ROOF_Z - CLIP_CLEAR    # 3.05 mm
CLIP_NOSE_Y = 3.15       # 45-deg lead-in chamfer at insertion nose


# ---------------------------------------------------------------------------
# 2D profile helpers -> 3D B-Rep builders
# ---------------------------------------------------------------------------
def _make_face_yz(pts_yz: list[tuple[float, float]], x: float = 0.0) -> Part.Face:
    vecs = [App.Vector(x, y, z) for y, z in pts_yz]
    vecs.append(vecs[0])
    wire = Part.makePolygon(vecs)
    return Part.Face(wire)


def _make_face_xy(pts_xy: list[tuple[float, float]], z: float = 0.0) -> Part.Face:
    vecs = [App.Vector(x, y, z) for x, y in pts_xy]
    vecs.append(vecs[0])
    wire = Part.makePolygon(vecs)
    return Part.Face(wire)


def petg_profile_yz() -> list[tuple[float, float]]:
    """Return CCW (y, z) polygon for the rigid PETG outer U-channel."""
    oh = OUTER_HALF
    sh = RIGID_SLOT_HALF
    ph = TPU_POCKET_HALF
    right = [
        (oh - CHAMFER_SPINE, 0.0),
        (oh, CHAMFER_SPINE),
        (oh, TOTAL_H - CHAMFER_OUTER_RIM),
        (oh - CHAMFER_OUTER_RIM, TOTAL_H),
        (sh + CHAMFER_INNER_RIM, TOTAL_H),
        (sh, TOTAL_H - CHAMFER_INNER_RIM),
        (sh, TPU_SHOULDER_Z1),
        (ph, TPU_SHOULDER_Z0),
        (ph, SPINE_H),
    ]
    left = [(-y, z) for y, z in reversed(right)]
    return right + left


def tpu_profile_yz() -> list[tuple[float, float]]:
    """Return CCW (y, z) polygon for the single-piece captive TPU U-liner."""
    sh = RIGID_SLOT_HALF
    ph = TPU_POCKET_HALF
    bh = TPU_BASE_HALF
    gh = TPU_BEAD_HALF
    # Outer boundary matches the PETG cavity exactly; inner boundary carries
    # twin 45-deg support-free grip beads pinching to 3.4 mm gap.
    outer_right = [
        (ph, SPINE_H),
        (ph, TPU_SHOULDER_Z0),
        (sh, TPU_SHOULDER_Z1),
    ]
    inner_right = [
        (bh, 11.0),
        (bh, 10.6),
        (gh, 9.9),
        (gh, 9.3),
        (bh, 8.6),
        (bh, 8.2),
        (gh, 7.5),
        (gh, 6.9),
        (bh, 6.2),
        (bh, BOARD_SEAT_Z),
    ]
    right = outer_right + inner_right
    # Close cleanly along the right side then mirror left side in reverse
    pts = (
        [(0.0, SPINE_H)]
        + outer_right
        + inner_right
        + [(-y, z) for y, z in reversed(inner_right)]
        + [(-y, z) for y, z in reversed(outer_right)]
    )
    # Remove the redundant midpoint on the bottom edge by constructing directly
    pts = (
        outer_right
        + inner_right
        + [(-y, z) for y, z in reversed(inner_right)]
        + [(-y, z) for y, z in reversed(outer_right)]
    )
    return pts


def _half_bowtie_xy(neck_y: float, lobe_y: float, x_start: float, x_end: float) -> list[tuple[float, float]]:
    """Symmetric XY half-bowtie polygon spanning x_start -> x_end."""
    # x_start can be slightly negative (-1.0) for clean boolean cut through end face
    right = [
        (x_start, neck_y),
        (POCKET_NECK_X, neck_y),
        (POCKET_FLARE_X, lobe_y),
        (x_end, lobe_y),
    ]
    left = [(x, -y) for x, y in reversed(right)]
    return right + left


def build_pocket_cutter(x_at_end: float = 0.0, direction: int = +1) -> Part.Shape:
    """Build the captive undercut snap-bowtie pocket cutter at one rail end.

    `direction = +1` cuts from x_at_end into +X; `direction = -1` cuts into -X.
    """
    x0 = -1.0  # slight overshoot past the end face for a crisp boolean cut
    x1 = POCKET_LEN

    # Lower narrow mouth: z from -0.5 to POCKET_LIP_Z
    w_mouth = Part.makePolygon(
        [App.Vector(x, y, -0.5) for x, y in _half_bowtie_xy(POCKET_NECK_Y, POCKET_MOUTH_Y, x0, x1)]
        + [App.Vector(x0, POCKET_NECK_Y, -0.5)]
    )
    s_mouth = Part.Face(w_mouth).extrude(App.Vector(0, 0, POCKET_LIP_Z + 0.5))

    # 45-deg captive undercut ramp: loft from POCKET_LIP_Z to POCKET_RAMP_Z
    pts_lo = _half_bowtie_xy(POCKET_NECK_Y, POCKET_MOUTH_Y, x0, x1)
    pts_hi = _half_bowtie_xy(POCKET_NECK_Y, POCKET_CHAMBER_Y, x0, x1)
    wire_lo = Part.makePolygon([App.Vector(x, y, POCKET_LIP_Z) for x, y in pts_lo] + [App.Vector(pts_lo[0][0], pts_lo[0][1], POCKET_LIP_Z)])
    wire_hi = Part.makePolygon([App.Vector(x, y, POCKET_RAMP_Z) for x, y in pts_hi] + [App.Vector(pts_hi[0][0], pts_hi[0][1], POCKET_RAMP_Z)])
    s_ramp = Part.makeLoft([wire_lo, wire_hi], True, True)

    # Upper captive chamber: z from POCKET_RAMP_Z to POCKET_ROOF_Z
    s_chamber = _make_face_xy(pts_hi, POCKET_RAMP_Z).extrude(App.Vector(0, 0, POCKET_ROOF_Z - POCKET_RAMP_Z))

    cutter = s_mouth.fuse(s_ramp).fuse(s_chamber).removeSplitter()

    if direction == -1:
        # Mirror across X=0 then shift to x_at_end
        m = App.Matrix()
        m.scale(-1.0, 1.0, 1.0)
        cutter = cutter.transformGeometry(m)
        # transformGeometry can flip orientation; mirror cleanly via rotate 180 around Z
        cutter = s_mouth.fuse(s_ramp).fuse(s_chamber).removeSplitter()
        cutter.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), 180.0)
    cutter.translate(App.Vector(x_at_end, 0, 0))
    return cutter


def build_straight_rail(length: float) -> tuple[Part.Shape, Part.Shape]:
    """Build (PETG shell, TPU liner) for a straight rail along X in [0, length].

    Local frame: spine on Z=0, board slot opening toward +Z, thickness along Y.
    """
    petg_face = _make_face_yz(petg_profile_yz(), x=0.0)
    petg = petg_face.extrude(App.Vector(length, 0, 0))

    # Cut captive snap-bowtie pockets at both ends
    c0 = build_pocket_cutter(0.0, direction=+1)
    c1 = build_pocket_cutter(length, direction=-1)
    petg = petg.cut(c0).cut(c1).removeSplitter()

    # Co-printed TPU U-liner runs cleanly along the rail (inset 0.2 mm at ends
    # so adjacent rails never pinch TPU at the seam)
    tpu_inset = 0.2
    tpu_face = _make_face_yz(tpu_profile_yz(), x=tpu_inset)
    tpu = tpu_face.extrude(App.Vector(length - 2.0 * tpu_inset, 0, 0))

    return petg, tpu


def build_snap_clip() -> Part.Shape:
    """Build one symmetric split-flexure snap-bowtie joiner clip.

    Local frame matches the rail spine pocket (centered at X=0 seam, Y=0,
    Z in [CLIP_Z0, CLIP_Z_TOP]). Prints support-free when flipped upside-down.
    """
    def full_bowtie_xy(neck_y: float, lobe_y: float) -> list[tuple[float, float]]:
        hl = CLIP_HALF_LEN
        nx = POCKET_NECK_X
        fx = POCKET_FLARE_X
        top = [
            (-hl, lobe_y),
            (-fx, lobe_y),
            (-nx, neck_y),
            (nx, neck_y),
            (fx, lobe_y),
            (hl, lobe_y),
        ]
        bot = [(x, -y) for x, y in reversed(top)]
        return top + bot

    def wire_at(neck_y: float, lobe_y: float, z: float) -> Part.Wire:
        pts = full_bowtie_xy(neck_y, lobe_y)
        vecs = [App.Vector(x, y, z) for x, y in pts]
        vecs.append(vecs[0])
        return Part.makePolygon(vecs)

    # Stacked loft/extrude zones (all slopes <= 45 deg)
    # 1) Flush tail: CLIP_Z0 .. CLIP_Z_LIP
    s1 = _make_face_xy(full_bowtie_xy(CLIP_NECK_Y, CLIP_TAIL_Y), CLIP_Z0).extrude(
        App.Vector(0, 0, CLIP_Z_LIP - CLIP_Z0)
    )
    # 2) Snap retention ramp: CLIP_Z_LIP .. CLIP_Z_RAMP
    s2 = Part.makeLoft(
        [
            wire_at(CLIP_NECK_Y, CLIP_TAIL_Y, CLIP_Z_LIP),
            wire_at(CLIP_NECK_Y, CLIP_BARB_Y, CLIP_Z_RAMP),
        ],
        True,
        True,
    )
    # 3) Captive snap barb body: CLIP_Z_RAMP .. CLIP_Z_CHAMFER
    s3 = _make_face_xy(full_bowtie_xy(CLIP_NECK_Y, CLIP_BARB_Y), CLIP_Z_RAMP).extrude(
        App.Vector(0, 0, CLIP_Z_CHAMFER - CLIP_Z_RAMP)
    )
    # 4) Lead-in chamfer nose: CLIP_Z_CHAMFER .. CLIP_Z_TOP
    s4 = Part.makeLoft(
        [
            wire_at(CLIP_NECK_Y, CLIP_BARB_Y, CLIP_Z_CHAMFER),
            wire_at(CLIP_NECK_Y, CLIP_NOSE_Y, CLIP_Z_TOP),
        ],
        True,
        True,
    )

    clip = s1.fuse(s2).fuse(s3).fuse(s4).removeSplitter()

    # Cut twin longitudinal flexure slits on +X and -X arms (leaving solid
    # central bridge |x| <= CLIP_BRIDGE_X for full tensile strength)
    slit_len = CLIP_HALF_LEN - CLIP_BRIDGE_X + 2.0
    slit_r = CLIP_SLIT_HALF
    for sign in (+1, -1):
        if sign > 0:
            box = Part.makeBox(slit_len, 2.0 * slit_r, 5.0, App.Vector(CLIP_BRIDGE_X, -slit_r, -1.0))
            cyl = Part.makeCylinder(slit_r, 5.0, App.Vector(CLIP_BRIDGE_X, 0.0, -1.0))
        else:
            box = Part.makeBox(slit_len, 2.0 * slit_r, 5.0, App.Vector(-CLIP_BRIDGE_X - slit_len, -slit_r, -1.0))
            cyl = Part.makeCylinder(slit_r, 5.0, App.Vector(-CLIP_BRIDGE_X, 0.0, -1.0))
        clip = clip.cut(box).cut(cyl)

    return clip.removeSplitter()


def _rail_to_board_bottom_edge(shape: Part.Shape, x_offset: float, y_board_edge: float) -> Part.Shape:
    """Transform a local rail (X=len, Y=thickness, Z=radial) onto a horizontal
    bottom board edge at Y = y_board_edge (board lies in XY, thickness in Z).

    Mapping:
      local X -> world X (+ x_offset)
      local Y -> world Z (board thickness centered at Z=0)
      local Z -> world Y (Z=BOARD_SEAT_Z maps to y_board_edge; spine at y_board_edge - 5.8)
    """
    s = shape.copy()
    # Rotate +90 deg around X: (x, y, z) -> (x, -z, y)
    # Wait: we want (x, y, z) -> (x, z, -y) so +Z_local -> +Y_world!
    # Rotating -90 deg around X maps: y' = z, z' = -y. Check:
    #   local (0, 0, +1) -> world (0, +1, 0)  (opening points +Y into board!)
    #   local (0, +1, 0) -> world (0, 0, -1)  (symmetric in Y anyway!)
    s.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), -90.0)
    s.translate(App.Vector(x_offset, y_board_edge - BOARD_SEAT_Z, 0.0))
    return s


def build_corner_cap() -> tuple[Part.Shape, Part.Shape]:
    """Build one 90-deg mitered corner cap in the Board Frame.

    Board corner sits at (0, 0); board extends into X >= 0, Y >= 0, Z in [-2, +2].
    Leg X runs to X = CORNER_BOARD_LEG - SEAM_GAP/2; Leg Y runs to Y = CORNER_BOARD_LEG - SEAM_GAP/2.
    """
    leg_end = CORNER_BOARD_LEG - SEAM_GAP / 2.0
    start_x = -BOARD_SEAT_Z - 2.0  # overshoot past outer corner before 45-deg miter clip
    extrude_len = leg_end - start_x

    # Build raw X-leg in board frame (board edge at Y=0, outer spine at Y=-5.8)
    petg_x = _make_face_yz(petg_profile_yz(), x=start_x).extrude(App.Vector(extrude_len, 0, 0))
    petg_x = _rail_to_board_bottom_edge(petg_x, 0.0, 0.0)

    tpu_x = _make_face_yz(tpu_profile_yz(), x=start_x).extrude(App.Vector(extrude_len - 0.2, 0, 0))
    tpu_x = _rail_to_board_bottom_edge(tpu_x, 0.0, 0.0)

    # Mirror/rotate X-leg into Y-leg (board edge at X=0, outer spine at X=-5.8)
    # Reflection across x = y swaps X and Y cleanly; equivalent to rotating -90 around Z then 180 around X=Y?
    # Better: Rotate +90 around Z maps (x, y, z) -> (-y, x, z), then flip X? No, our profile is symmetric in Z!
    # Check: rotate 180 around axis (1, 1, 0) swaps (x, y, z) -> (y, x, -z) — exact rigid rotation!
    petg_y = petg_x.copy()
    petg_y.rotate(App.Vector(0, 0, 0), App.Vector(1, 1, 0), 180.0)
    tpu_y = tpu_x.copy()
    tpu_y.rotate(App.Vector(0, 0, 0), App.Vector(1, 1, 0), 180.0)

    # Half-space boxes for exact 45-deg miter clip along plane x = y
    big = 200.0
    # Keep x >= y: polygon in XY with (x - y >= 0)
    keep_x_face = _make_face_xy([(-big, -big), (big, -big), (big, big)], z=-50.0)
    keep_x_vol = keep_x_face.extrude(App.Vector(0, 0, 100.0))

    keep_y_face = _make_face_xy([(-big, -big), (big, big), (-big, big)], z=-50.0)
    keep_y_vol = keep_y_face.extrude(App.Vector(0, 0, 100.0))

    petg_corner = petg_x.common(keep_x_vol).fuse(petg_y.common(keep_y_vol)).removeSplitter()
    tpu_corner = tpu_x.common(keep_x_vol).fuse(tpu_y.common(keep_y_vol)).removeSplitter()

    # Sleek 45-deg outer corner chamfer (keeps x + y >= CORNER_NOSE_SUM)
    # Also acts as a flat built-in printing foot for 45-deg support-free printing!
    c = CORNER_NOSE_SUM
    nose_cut_face = _make_face_xy([(-big, -big), (c + big, -big), (-big, c + big)], z=-50.0)
    nose_cut_vol = nose_cut_face.extrude(App.Vector(0, 0, 100.0))
    petg_corner = petg_corner.cut(nose_cut_vol).removeSplitter()

    # Cut captive snap-bowtie pockets at the free ends of both corner legs
    # End of Leg X is at X = leg_end (cutting into -X)
    pocket_x = build_pocket_cutter(leg_end, direction=-1)
    pocket_x = _rail_to_board_bottom_edge(pocket_x, 0.0, 0.0)

    pocket_y = pocket_x.copy()
    pocket_y.rotate(App.Vector(0, 0, 0), App.Vector(1, 1, 0), 180.0)

    petg_corner = petg_corner.cut(pocket_x).cut(pocket_y).removeSplitter()

    return petg_corner, tpu_corner


# ---------------------------------------------------------------------------
# Assembly placement helpers
# ---------------------------------------------------------------------------
def _place_on_edge(shape: Part.Shape, edge: str, offset_along: float) -> Part.Shape:
    """Place a local rail/clip shape onto one of the 4 edges of the centered board.

    Board spans X in [-BOARD_W/2, +BOARD_W/2], Y in [-BOARD_H/2, +BOARD_H/2], Z in [-2, +2].
    For `bottom` / `top`, `offset_along` is the local X=0 world X coordinate.
    For `left` / `right`, `offset_along` is the local X=0 world Y coordinate.
    """
    half_w = BOARD_W / 2.0
    half_h = BOARD_H / 2.0
    if edge == "bottom":
        return _rail_to_board_bottom_edge(shape, offset_along, -half_h)
    if edge == "top":
        s = _rail_to_board_bottom_edge(shape, 0.0, 0.0)
        s.rotate(App.Vector(0, 0, 0), App.Vector(1, 0, 0), 180.0)
        s.translate(App.Vector(offset_along, half_h, 0.0))
        return s
    if edge == "left":
        # Rotate bottom-edge rail +90 around Z? Wait:
        # bottom edge has opening +Y, rail along +X.
        # Rotate -90 around Z -> opening +X, rail along -Y.
        # Better: rotate 180 around (1,1,0) swaps X<->Y -> opening +X, rail along +Y!
        s = _rail_to_board_bottom_edge(shape, 0.0, 0.0)
        s.rotate(App.Vector(0, 0, 0), App.Vector(1, 1, 0), 180.0)
        s.translate(App.Vector(-half_w, offset_along, 0.0))
        return s
    if edge == "right":
        s = _rail_to_board_bottom_edge(shape, 0.0, 0.0)
        s.rotate(App.Vector(0, 0, 0), App.Vector(1, 1, 0), 180.0)
        s.rotate(App.Vector(0, 0, 0), App.Vector(0, 1, 0), 180.0)
        s.translate(App.Vector(half_w, offset_along, 0.0))
        return s
    raise ValueError(f"Unknown edge: {edge}")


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


def _build_charuco_visual_board() -> tuple[Part.Shape, Part.Shape]:
    """Build reference 4 mm Coroplast board + thin visual 5x3 ChArUco squares."""
    board = Part.makeBox(
        BOARD_W,
        BOARD_H,
        BOARD_T,
        App.Vector(-BOARD_W / 2.0, -BOARD_H / 2.0, -BOARD_T / 2.0),
    )

    # Purely visual 0.15 mm thin dark squares on the +Z face so the bezel clearance
    # around a 5x3 ChArUco pattern is immediately visible in FreeCAD
    cols, rows = 5, 3
    usable_w = BOARD_W - 2.0 * CALIB_MARGIN
    usable_h = BOARD_H - 2.0 * CALIB_MARGIN
    sq = min(usable_w / cols, usable_h / rows)
    grid_w = sq * cols
    grid_h = sq * rows
    x0 = -grid_w / 2.0
    y0 = -grid_h / 2.0

    squares = []
    for r in range(rows):
        for c in range(cols):
            if (r + c) % 2 == 0:
                squares.append(
                    Part.makeBox(sq, sq, 0.15, App.Vector(x0 + c * sq, y0 + r * sq, BOARD_T / 2.0))
                )
    pattern = Part.makeCompound(squares)
    return board, pattern


def main() -> int:
    GEN.mkdir(parents=True, exist_ok=True)

    # Colors (RGB 0..1)
    COL_PETG = (0.16, 0.19, 0.23)       # sleek matte charcoal PETG
    COL_TPU = (0.12, 0.62, 0.68)        # FreeMoCap teal 95A TPU grip liner
    COL_CLIP = (0.90, 0.52, 0.16)       # warm orange PETG snap-bowtie clip
    COL_BOARD = (0.95, 0.95, 0.93)      # white 4 mm Coroplast board
    COL_PATTERN = (0.10, 0.10, 0.11)    # dark ChArUco reference squares

    # -----------------------------------------------------------------------
    # Build canonical master solids once and validate geometry + clearances
    # -----------------------------------------------------------------------
    long_len = LONG_RAIL_LEN - SEAM_GAP
    short_len = SHORT_RAIL_LEN - SEAM_GAP

    long_petg, long_tpu = build_straight_rail(long_len)
    short_petg, short_tpu = build_straight_rail(short_len)
    corner_petg, corner_tpu = build_corner_cap()
    snap_clip = build_snap_clip()

    # Validate solid validity & zero clash between PETG, TPU, and Snap Clip
    assert long_petg.isValid() and long_petg.Volume > 0
    assert long_tpu.isValid() and long_tpu.Volume > 0
    assert short_petg.isValid() and short_petg.Volume > 0
    assert short_tpu.isValid() and short_tpu.Volume > 0
    assert corner_petg.isValid() and corner_petg.Volume > 0
    assert corner_tpu.isValid() and corner_tpu.Volume > 0
    assert snap_clip.isValid() and snap_clip.Volume > 0

    # Check PETG-to-TPU clash (must touch only on shared boundary, zero volume overlap)
    petg_tpu_overlap = long_petg.common(long_tpu).Volume
    corner_petg_tpu_overlap = corner_petg.common(corner_tpu).Volume
    assert petg_tpu_overlap < 1e-3, f"PETG/TPU overlap on rail: {petg_tpu_overlap}"
    assert corner_petg_tpu_overlap < 1e-3, f"PETG/TPU overlap on corner: {corner_petg_tpu_overlap}"

    # Check seated Snap Clip clearance inside two mating rails across X=0
    rail_left = long_petg.copy()
    rail_left.translate(App.Vector(-long_len - SEAM_GAP / 2.0, 0, 0))
    rail_right = long_petg.copy()
    rail_right.translate(App.Vector(SEAM_GAP / 2.0, 0, 0))
    clip_overlap_l = snap_clip.common(rail_left).Volume
    clip_overlap_r = snap_clip.common(rail_right).Volume
    assert clip_overlap_l < 1e-3, f"Clip/rail-left overlap: {clip_overlap_l}"
    assert clip_overlap_r < 1e-3, f"Clip/rail-right overlap: {clip_overlap_r}"

    # Check seated Snap Clip clearance inside Corner Leg X + Long Rail
    corner_test = corner_petg.copy()
    clip_corner_test = _rail_to_board_bottom_edge(snap_clip, CORNER_BOARD_LEG, 0.0)
    clip_corner_overlap = clip_corner_test.common(corner_test).Volume
    assert clip_corner_overlap < 1e-3, f"Clip/corner overlap: {clip_corner_overlap}"

    # -----------------------------------------------------------------------
    # Create FreeCAD document with GUI colors if available
    # -----------------------------------------------------------------------
    has_gui = False
    try:
        import FreeCADGui as Gui
        from PySide import QtWidgets
        Gui.showMainWindow()
        Gui.getMainWindow().hide()
        QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
        sys.stdout = sys.__stdout__
        sys.stderr = sys.__stderr__
        has_gui = True
    except Exception:
        has_gui = False

    doc = App.newDocument("ChArUco_Edge_Frame_R001")

    # -----------------------------------------------------------------------
    # Group 1: Full 24" x 18" Frame Assembly
    # -----------------------------------------------------------------------
    grp_full = doc.addObject("App::DocumentObjectGroup", "Full_Frame_Assembly")

    board_shape, pattern_shape = _build_charuco_visual_board()
    _add_part(doc, grp_full, "ChArUco_Board_4mm_Ref", board_shape, COL_BOARD, transparency=15)
    _add_part(doc, grp_full, "ChArUco_5x3_Pattern_Ref", pattern_shape, COL_PATTERN, transparency=0)

    half_w = BOARD_W / 2.0
    half_h = BOARD_H / 2.0

    # 4 Corners
    corner_specs = [
        ("BL", (-half_w, -half_h), 0.0),
        ("BR", (half_w, -half_h), 90.0),
        ("TR", (half_w, half_h), 180.0),
        ("TL", (-half_w, half_h), 270.0),
    ]
    for tag, (cx, cy), rot_z in corner_specs:
        cp = corner_petg.copy()
        ct = corner_tpu.copy()
        if rot_z:
            cp.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), rot_z)
            ct.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), rot_z)
        cp.translate(App.Vector(cx, cy, 0.0))
        ct.translate(App.Vector(cx, cy, 0.0))
        _add_part(doc, grp_full, f"Corner_{tag}_PETG", cp, COL_PETG)
        _add_part(doc, grp_full, f"Corner_{tag}_TPU", ct, COL_TPU)

    # 4 Long Rails (2 bottom, 2 top)
    long_starts = [-LONG_RAIL_LEN + SEAM_GAP / 2.0, SEAM_GAP / 2.0]
    for edge in ("bottom", "top"):
        for idx, x_start in enumerate(long_starts, start=1):
            rp = _place_on_edge(long_petg, edge, x_start)
            rt = _place_on_edge(long_tpu, edge, x_start)
            _add_part(doc, grp_full, f"Rail_{edge.title()}_{idx}_PETG", rp, COL_PETG)
            _add_part(doc, grp_full, f"Rail_{edge.title()}_{idx}_TPU", rt, COL_TPU)

    # 4 Short Rails (2 left, 2 right)
    short_starts = [-SHORT_RAIL_LEN + SEAM_GAP / 2.0, SEAM_GAP / 2.0]
    for edge in ("left", "right"):
        for idx, y_start in enumerate(short_starts, start=1):
            rp = _place_on_edge(short_petg, edge, y_start)
            rt = _place_on_edge(short_tpu, edge, y_start)
            _add_part(doc, grp_full, f"Rail_{edge.title()}_{idx}_PETG", rp, COL_PETG)
            _add_part(doc, grp_full, f"Rail_{edge.title()}_{idx}_TPU", rt, COL_TPU)

    # 12 Snap Joiner Clips (3 per side)
    clip_idx = 0
    for edge in ("bottom", "top"):
        for seam_x in (-LONG_RAIL_LEN, 0.0, LONG_RAIL_LEN):
            clip_idx += 1
            cl = _place_on_edge(snap_clip, edge, seam_x)
            _add_part(doc, grp_full, f"Snap_Clip_{clip_idx:02d}", cl, COL_CLIP)
    for edge in ("left", "right"):
        for seam_y in (-SHORT_RAIL_LEN, 0.0, SHORT_RAIL_LEN):
            clip_idx += 1
            cl = _place_on_edge(snap_clip, edge, seam_y)
            _add_part(doc, grp_full, f"Snap_Clip_{clip_idx:02d}", cl, COL_CLIP)

    # -----------------------------------------------------------------------
    # Group 2: Exploded Corner & Snap-Joint Demo (placed neatly to the right)
    # -----------------------------------------------------------------------
    grp_demo = doc.addObject("App::DocumentObjectGroup", "Exploded_Corner_Demo")
    dx0, dy0 = 430.0, -140.0

    # Small 120 x 120 x 4 mm Coroplast sample coupon
    demo_board = Part.makeBox(120.0, 120.0, BOARD_T, App.Vector(dx0, dy0, -BOARD_T / 2.0))
    _add_part(doc, grp_demo, "Demo_Board_Coupon_4mm", demo_board, COL_BOARD, transparency=20)

    # Corner cap slid slightly away diagonally (-12, -12) to reveal board + TPU grip
    dc_p = corner_petg.copy()
    dc_t = corner_tpu.copy()
    dc_p.translate(App.Vector(dx0 - 10.0, dy0 - 10.0, 0.0))
    dc_t.translate(App.Vector(dx0 - 10.0, dy0 - 10.0, 0.0))
    _add_part(doc, grp_demo, "Demo_Corner_PETG", dc_p, COL_PETG)
    _add_part(doc, grp_demo, "Demo_Corner_TPU", dc_t, COL_TPU)

    # Short 60 mm test rail on bottom edge (seated on board, ready to meet corner)
    test_rail_len = 60.0
    tr_p, tr_t = build_straight_rail(test_rail_len)
    tr_p_bot = _rail_to_board_bottom_edge(tr_p, dx0 + CORNER_BOARD_LEG + 4.0, dy0)
    tr_t_bot = _rail_to_board_bottom_edge(tr_t, dx0 + CORNER_BOARD_LEG + 4.0, dy0)
    _add_part(doc, grp_demo, "Demo_Test_Rail_X_PETG", tr_p_bot, COL_PETG)
    _add_part(doc, grp_demo, "Demo_Test_Rail_X_TPU", tr_t_bot, COL_TPU)

    # Exploded snap clip pulled outward (-16 mm in Y) right beneath the X seam
    cl_exp = _rail_to_board_bottom_edge(snap_clip, dx0 + CORNER_BOARD_LEG - 3.0, dy0 - 18.0)
    _add_part(doc, grp_demo, "Demo_Snap_Clip_Exploded", cl_exp, COL_CLIP)

    # Second 60 mm test rail on left edge with a SEATED snap clip showing flush fit
    tr_p_left = _rail_to_board_bottom_edge(tr_p, 0.0, 0.0)
    tr_p_left.rotate(App.Vector(0, 0, 0), App.Vector(1, 1, 0), 180.0)
    tr_p_left.translate(App.Vector(dx0 - 10.0, dy0 - 10.0 + CORNER_BOARD_LEG + SEAM_GAP / 2.0, 0.0))
    tr_t_left = _rail_to_board_bottom_edge(tr_t, 0.0, 0.0)
    tr_t_left.rotate(App.Vector(0, 0, 0), App.Vector(1, 1, 0), 180.0)
    tr_t_left.translate(App.Vector(dx0 - 10.0, dy0 - 10.0 + CORNER_BOARD_LEG + SEAM_GAP / 2.0, 0.0))
    _add_part(doc, grp_demo, "Demo_Test_Rail_Y_PETG", tr_p_left, COL_PETG)
    _add_part(doc, grp_demo, "Demo_Test_Rail_Y_TPU", tr_t_left, COL_TPU)

    cl_seated = _rail_to_board_bottom_edge(snap_clip, 0.0, 0.0)
    cl_seated.rotate(App.Vector(0, 0, 0), App.Vector(1, 1, 0), 180.0)
    cl_seated.translate(App.Vector(dx0 - 10.0, dy0 - 10.0 + CORNER_BOARD_LEG, 0.0))
    _add_part(doc, grp_demo, "Demo_Snap_Clip_Seated", cl_seated, COL_CLIP)

    # -----------------------------------------------------------------------
    # Group 3: Cross-Section Cutaway Slice (25 mm print-orientation swatch)
    # -----------------------------------------------------------------------
    grp_sec = doc.addObject("App::DocumentObjectGroup", "Cross_Section_Swatch")
    sx0, sy0 = 430.0, 90.0

    # Cut right through the middle of the snap-clip lobe (x=12 mm from seam)
    swatch_len = 28.0
    sw_p, sw_t = build_straight_rail(swatch_len)
    # Place in PRINT ORIENTATION (spine on Z=0, U-channel opening pointing +Z!)
    sw_p_print = sw_p.copy()
    sw_t_print = sw_t.copy()
    sw_p_print.translate(App.Vector(sx0, sy0, 0.0))
    sw_t_print.translate(App.Vector(sx0, sy0, 0.0))
    _add_part(doc, grp_sec, "Print_Orientation_Swatch_PETG", sw_p_print, COL_PETG)
    _add_part(doc, grp_sec, "Print_Orientation_Swatch_TPU", sw_t_print, COL_TPU)

    # Seated half-clip inside the swatch end (showing captive undercut in cross section!)
    half_clip = snap_clip.common(Part.makeBox(40.0, 40.0, 20.0, App.Vector(0.0, -20.0, -5.0)))
    half_clip.translate(App.Vector(sx0, sy0, 0.0))
    _add_part(doc, grp_sec, "Print_Orientation_Swatch_Clip", half_clip, COL_CLIP)

    # Reference 4 mm board strip sitting inside the swatch
    sw_board = Part.makeBox(swatch_len, BOARD_T, 22.0, App.Vector(sx0, sy0 - BOARD_T / 2.0, BOARD_SEAT_Z))
    _add_part(doc, grp_sec, "Print_Orientation_Swatch_Board", sw_board, COL_BOARD, transparency=35)

    doc.recompute()

    # -----------------------------------------------------------------------
    # Save native .FCStd, verify ZIP + Document.xml + reopen
    # -----------------------------------------------------------------------
    target = GEN / "charuco-frame-r001.FCStd"
    doc.saveAs(str(target))

    with zipfile.ZipFile(target, "r") as zf:
        assert zf.testzip() is None, "Saved FCStd failed ZIP integrity test"
        assert "Document.xml" in zf.namelist(), "Saved FCStd missing Document.xml"

    # Export lightweight preview meshes (for crisp annotated diagrams + sanity checks)
    mesh_dir = GEN / "meshes"
    mesh_dir.mkdir(exist_ok=True)
    import MeshPart
    mesh_exports = {
        "long_petg": long_petg,
        "long_tpu": long_tpu,
        "short_petg": short_petg,
        "short_tpu": short_tpu,
        "corner_petg": corner_petg,
        "corner_tpu": corner_tpu,
        "snap_clip": snap_clip,
        "swatch_petg": sw_p,
        "swatch_tpu": sw_t,
        "swatch_clip": snap_clip.common(Part.makeBox(40.0, 40.0, 20.0, App.Vector(0.0, -20.0, -5.0))),
        "swatch_board": Part.makeBox(swatch_len, BOARD_T, 22.0, App.Vector(0.0, -BOARD_T / 2.0, BOARD_SEAT_Z)),
    }
    for mname, mshape in mesh_exports.items():
        m = MeshPart.meshFromShape(Shape=mshape, LinearDeflection=0.05, AngularDeflection=0.25, Relative=False)
        m.write(str(mesh_dir / f"{mname}.stl"))

    # Also export demo assembly meshes in world coordinates for exact preview rendering
    for obj in list(grp_demo.Group) + [doc.getObject("ChArUco_Board_4mm_Ref"), doc.getObject("ChArUco_5x3_Pattern_Ref")]:
        m = MeshPart.meshFromShape(Shape=obj.Shape, LinearDeflection=0.1, AngularDeflection=0.3, Relative=False)
        m.write(str(mesh_dir / f"{obj.Name}.stl"))

    snapshots = {}

    # Close, reopen to verify round-trip integrity, then close cleanly
    App.closeDocument(doc.Name)
    reopened = App.openDocument(str(target))
    part_objs = [o for o in reopened.Objects if o.isDerivedFrom("Part::Feature")]
    assert len(part_objs) >= 35, f"Unexpected part count: {len(part_objs)}"
    assert all(o.Shape.isValid() for o in part_objs), "Invalid shape after reopen"
    App.closeDocument(reopened.Name)

    # Also export the 4 printable STL/STEP trial parts for reference metrics
    # Compute mass estimates (PETG 1.27 g/cm3, TPU 1.21 g/cm3)
    petg_total_cm3 = (
        4 * long_petg.Volume + 4 * short_petg.Volume + 4 * corner_petg.Volume + 12 * snap_clip.Volume
    ) / 1000.0
    tpu_total_cm3 = (
        4 * long_tpu.Volume + 4 * short_tpu.Volume + 4 * corner_tpu.Volume
    ) / 1000.0

    report = {
        "revision": "r001",
        "units": "mm",
        "board_nominal": {"width": BOARD_W, "height": BOARD_H, "thickness": BOARD_T},
        "printer_target": {"model": "Snapmaker U1", "build_volume_mm": [270, 270, 270]},
        "segments": {
            "corners": {"count": 4, "board_leg_mm": CORNER_BOARD_LEG, "outer_footprint_mm": round(CORNER_BOARD_LEG + BOARD_SEAT_Z, 2)},
            "long_rails": {"count": 4, "length_mm": round(long_len, 2)},
            "short_rails": {"count": 4, "length_mm": round(short_len, 2)},
            "snap_clips": {"count": 12, "length_mm": round(2.0 * CLIP_HALF_LEN, 2)},
        },
        "profile": {
            "outer_thickness_mm": round(2.0 * OUTER_HALF, 2),
            "radial_height_mm": TOTAL_H,
            "bezel_overlap_mm": round(TOTAL_H - BOARD_SEAT_Z, 2),
            "rigid_petg_slot_mm": round(2.0 * RIGID_SLOT_HALF, 2),
            "tpu_bead_grip_gap_mm": round(2.0 * TPU_BEAD_HALF, 2),
        },
        "clearances_verified": {
            "petg_tpu_rail_overlap_mm3": round(petg_tpu_overlap, 6),
            "petg_tpu_corner_overlap_mm3": round(corner_petg_tpu_overlap, 6),
            "clip_rail_left_overlap_mm3": round(clip_overlap_l, 6),
            "clip_rail_right_overlap_mm3": round(clip_overlap_r, 6),
            "clip_corner_overlap_mm3": round(clip_corner_overlap, 6),
        },
        "volume_estimates_solid": {
            "petg_total_cm3": round(petg_total_cm3, 2),
            "tpu_total_cm3": round(tpu_total_cm3, 2),
            "petg_solid_mass_g": round(petg_total_cm3 * 1.27, 1),
            "tpu_solid_mass_g": round(tpu_total_cm3 * 1.21, 1),
        },
        "native_file": str(target.relative_to(ROOT)),
        "sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
        "part_count": len(part_objs),
        "all_shapes_valid": True,
        "zip_and_reopen_verified": True,
        "physical_fit_status": "untested concept demo",
        "snapshots": snapshots,
    }
    (GEN / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print("CHARUCO_FRAME_R001_OK")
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
