"""Build R007 Connected Semi-B5 (252 mm) Double-Corner Edge Stays for Snapmaker U1.

Connects two mirrored R006 arched-vault corner stays (55 x 55 mm, 2.24 mm dome,
0.48 mm PETG + 4-layer TPU + 0.48 mm PLA spacer with 10 baby support pins) along
the 252 mm fore-edge of a Kokuyo Campus Semi-B5 (JIS S 5504 6号, 179 x 252 mm)
notebook using a continuous, whisper-thin 0.48 mm PETG ribbon (10 mm wide,
feathered to 0.16 mm on the outer desk edge) so the corners stay locked in place
with zero tape and lay completely flat on the desk.

Two complete 252 mm edge bars (Front Cover + Back Cover = all 4 corners) fit
together on a single Snapmaker U1 270 x 270 mm build plate with room for the
prime tower at Y = 214.5 mm. Slice at 100% scale (0.16 mm uniform layers).
"""

from __future__ import annotations

import json
import math
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

import FreeCAD
import Mesh
import MeshPart
import Part

ROOT = Path(__file__).resolve().parents[3]
GEN_DIR = ROOT / "generated" / "notebook-corner-stay"
U1_TEMPLATE_3MF = ROOT / "designs/eye-tracker/mouse/references/skull/orca-source-project.3mf"

# --- Exact Snapmaker Orca uniform 0.16 mm layer boundaries (14 layers = 2.24 mm) ---
LAYER_H = 0.16
Z_L1 = 0.16            # L1: PETG outer feather edge + 7 flush TPU rivet feet/corner + PLA tab base
Z_PETG_TOP = 0.48      # L3: Top of 0.48 mm (3-layer) PETG base & connecting ribbon
Z_PLA_TOP = 0.96       # L6: Top of stronger 0.48 mm (3-layer) grounded PLA spacer
Z_ARCH_BASE = 1.12     # L7: Base of deep interior TPU arch
Z_ARCH_1 = 1.28        # L8: Arch corbel stage 1
Z_ARCH_2 = 1.44        # L9: Arch corbel stage 2 (top of baby PLA support pins)
Z_ARCH_CROWN = 1.60    # L10: Vault ceiling (1.12 mm pocket height; 0.16 mm above pin tips)
Z_TPU_SHOULDER = 1.92  # L12: Outer dome shoulder
Z_TPU_PEAK = 2.24      # L14: Smooth domed crown peak (0.64 mm = 4 full layers TPU)

# --- Kokuyo Campus Semi-B5 (JIS S 5504 6号: 179 x 252 mm) fore-edge span ---
NOTEBOOK_EDGE_MM = 252.0
EDGE_GIVE_MM = 1.0           # +1.0 mm slip give + ~0.5 mm PETG shrinkage allowance -> ~252.5 mm printed
SEAM_W = 3.20                # Slim 3.2 mm closed outer border on each corner
INNER_SPAN_MM = NOTEBOOK_EDGE_MM + EDGE_GIVE_MM          # 253.00 mm pocket-to-pocket
TOTAL_BAR_LEN = INNER_SPAN_MM + 2.0 * SEAM_W             # 259.40 mm outer-to-outer (fits 270 mm U1 bed!)

# Super-thin PETG connecting ribbon along y = 0 .. RIBBON_W
RIBBON_W = 10.0              # 10 mm wide flat 0.48 mm PETG strip connecting Left & Right corners

# --- Corner stay dimensions (exact R006 55 x 55 mm native scale) ---
LEG_LEN = 55.0
R_APEX = 3.2
R_TIP = 2.4
SCALLOP_DEPTH = 1.8

PETG_TOP_XY_INSET = 1.20
TPU_MOUTH_RECESS = 1.20
INNER_CORNER_R = 1.60
PLA_XY_GAP = 0.60

ARCH_INSET_1 = 4.60
ARCH_INSET_2 = 6.60
ARCH_INSET_CROWN = 9.20

APEX_RIVET_XY = (2.10, 2.10)
APEX_FOOT_R = 1.15
APEX_NECK_R = 0.68

LEG_RIVET_POS = (13.0, 25.5, 38.0)
LEG_RIVET_OFFSET = 2.05
LEG_FOOT_LEN = 6.0
LEG_FOOT_W = 1.90
LEG_NECK_LEN = 4.6
LEG_NECK_W = 1.10

TAB_WIDTH = 18.0
TAB_EXTEND = 12.0
TAB_CORNER_R = 3.5
TAB_HOLE_R = 2.5

PIN_BASE_R = 0.90
PIN_TIP_R = 0.40
PIN_TOP_Z = Z_ARCH_2

# 2 complete connected 252 mm bars on one Snapmaker U1 bed (X ∈ [0.5, 270.5], Y ∈ [1.0, 271.0])
# Leaves Y = 190 .. 270 mm completely open for the prime tower at (13, 214.5)!
PLATE_BARS = [
    ("Front_Edge", 135.5, 56.0),
    ("Back_Edge",  135.5, 146.0),
]


def _v(x: float, y: float, z: float = 0.0) -> FreeCAD.Vector:
    return FreeCAD.Vector(float(x), float(y), float(z))


def _scalloped_corner_wire(
    xy_inset: float,
    mouth_recess: float,
    z: float,
    n_arc: int = 8,
    n_mouth: int = 16,
) -> Part.Wire:
    s2 = math.sqrt(2.0)
    l_eff = LEG_LEN - mouth_recess * s2
    x0 = xy_inset
    y0 = xy_inset
    x_tip = l_eff - y0
    y_tip = l_eff - x0
    assert x_tip - x0 > 10.0

    r_a = max(1.2, R_APEX - 0.35 * xy_inset)
    r_t = max(1.0, R_TIP - 0.18 * xy_inset)
    d_t = r_t * (1.0 + s2)

    pts: list[FreeCAD.Vector] = []

    cx_a, cy_a = x0 + r_a, y0 + r_a
    for i in range(n_arc + 1):
        ang = math.pi + (0.5 * math.pi) * (i / n_arc)
        pts.append(_v(cx_a + r_a * math.cos(ang), cy_a + r_a * math.sin(ang), z))

    p_x_mouth = _v(x_tip - d_t + r_t / s2, y0 + r_t * (1.0 + 1.0 / s2), z)
    cx_xt, cy_xt = x_tip - d_t, y0 + r_t
    for i in range(n_arc + 1):
        ang = -0.5 * math.pi + (0.75 * math.pi) * (i / n_arc)
        pts.append(_v(cx_xt + r_t * math.cos(ang), cy_xt + r_t * math.sin(ang), z))

    p_y_mouth = _v(x0 + r_t * (1.0 + 1.0 / s2), y_tip - d_t + r_t / s2, z)
    mid = (p_x_mouth + p_y_mouth) * 0.5
    scallop = max(0.3, SCALLOP_DEPTH * (1.0 - 0.04 * mouth_recess))
    ctrl = _v(mid.x - (2.0 * scallop) / s2, mid.y - (2.0 * scallop) / s2, z)
    for i in range(1, n_mouth):
        t = i / n_mouth
        u = 1.0 - t
        bx = u * u * p_x_mouth.x + 2.0 * u * t * ctrl.x + t * t * p_y_mouth.x
        by = u * u * p_x_mouth.y + 2.0 * u * t * ctrl.y + t * t * p_y_mouth.y
        pts.append(_v(bx, by, z))

    cx_yt, cy_yt = x0 + r_t, y_tip - d_t
    for i in range(n_arc + 1):
        ang = 0.25 * math.pi + (0.75 * math.pi) * (i / n_arc)
        pts.append(_v(cx_yt + r_t * math.cos(ang), cy_yt + r_t * math.sin(ang), z))

    pts.append(pts[0])
    return Part.makePolygon(pts)


def _pocket_wire(inset_xy: float, outer_diag_sum: float, r_inner: float, z: float, n_arc: int = 8) -> Part.Wire:
    leg = outer_diag_sum - 2.0 * inset_xy
    assert leg > 8.0
    pts: list[FreeCAD.Vector] = []
    cx, cy = inset_xy + r_inner, inset_xy + r_inner
    for i in range(n_arc + 1):
        ang = math.pi + (0.5 * math.pi) * (i / n_arc)
        pts.append(_v(cx + r_inner * math.cos(ang), cy + r_inner * math.sin(ang), z))
    pts.append(_v(inset_xy + leg, inset_xy, z))
    pts.append(_v(inset_xy, inset_xy + leg, z))
    pts.append(pts[0])
    return Part.makePolygon(pts)


def _pocket_cavity_prism(inset_xy: float, outer_diag_sum: float, r_inner: float, z0: float, h: float) -> Part.Shape:
    return Part.Face(_pocket_wire(inset_xy, outer_diag_sum, r_inner, z0)).extrude(_v(0.0, 0.0, h))


def _stadium_prism(cx: float, cy: float, length: float, width: float, along_x: bool, z0: float, h: float) -> Part.Shape:
    r = 0.5 * width
    half_straight = 0.5 * (length - width)
    assert half_straight > 0.0
    if along_x:
        c1 = Part.makeCylinder(r, h, _v(cx - half_straight, cy, z0))
        c2 = Part.makeCylinder(r, h, _v(cx + half_straight, cy, z0))
        box = Part.makeBox(2.0 * half_straight, width, h, _v(cx - half_straight, cy - r, z0))
    else:
        c1 = Part.makeCylinder(r, h, _v(cx, cy - half_straight, z0))
        c2 = Part.makeCylinder(r, h, _v(cx, cy + half_straight, z0))
        box = Part.makeBox(width, 2.0 * half_straight, h, _v(cx - r, cy - half_straight, z0))
    return c1.fuse(c2).fuse(box).removeSplitter()


def _make_rivet_anchors() -> Part.Shape:
    parts: list[Part.Shape] = []
    ax, ay = APEX_RIVET_XY
    parts.append(Part.makeCylinder(APEX_FOOT_R, Z_L1, _v(ax, ay, 0.0)))
    parts.append(Part.makeCylinder(APEX_NECK_R, Z_PETG_TOP - Z_L1, _v(ax, ay, Z_L1)))
    for pos in LEG_RIVET_POS:
        parts.append(_stadium_prism(pos, LEG_RIVET_OFFSET, LEG_FOOT_LEN, LEG_FOOT_W, True, 0.0, Z_L1))
        parts.append(_stadium_prism(pos, LEG_RIVET_OFFSET, LEG_NECK_LEN, LEG_NECK_W, True, Z_L1, Z_PETG_TOP - Z_L1))
        parts.append(_stadium_prism(LEG_RIVET_OFFSET, pos, LEG_FOOT_LEN, LEG_FOOT_W, False, 0.0, Z_L1))
        parts.append(_stadium_prism(LEG_RIVET_OFFSET, pos, LEG_NECK_LEN, LEG_NECK_W, False, Z_L1, Z_PETG_TOP - Z_L1))

    fused = parts[0]
    for s in parts[1:]:
        fused = fused.fuse(s)
    return fused.removeSplitter()


def _make_grounded_pull_tab_raw(z0: float, h: float) -> Part.Shape:
    s2 = math.sqrt(2.0)
    u_in = (LEG_LEN - 14.0) / s2
    u_out = LEG_LEN / s2 + TAB_EXTEND
    hw = 0.5 * TAB_WIDTH
    r = TAB_CORNER_R

    edges = [
        Part.makeLine(_v(u_in, -hw, z0), _v(u_out - r, -hw, z0)),
        Part.Arc(
            _v(u_out - r, -hw, z0),
            _v(u_out - r + r / s2, -hw + r - r / s2, z0),
            _v(u_out, -hw + r, z0),
        ).toShape(),
        Part.makeLine(_v(u_out, -hw + r, z0), _v(u_out, hw - r, z0)),
        Part.Arc(
            _v(u_out, hw - r, z0),
            _v(u_out - r + r / s2, hw - r + r / s2, z0),
            _v(u_out - r, hw, z0),
        ).toShape(),
        Part.makeLine(_v(u_out - r, hw, z0), _v(u_in, hw, z0)),
        Part.makeLine(_v(u_in, hw, z0), _v(u_in, -hw, z0)),
    ]
    solid = Part.Face(Part.Wire(edges)).extrude(_v(0.0, 0.0, h))
    hole = Part.makeCylinder(TAB_HOLE_R, h + 1.0, _v(LEG_LEN / s2 + 0.55 * TAB_EXTEND, 0.0, z0 - 0.5))
    solid = solid.cut(hole)
    solid.rotate(_v(0, 0, 0), _v(0, 0, 1), 45.0)
    return solid.removeSplitter()


def get_baby_pin_xy_coords() -> list[tuple[float, float]]:
    s2 = math.sqrt(2.0)
    pins: list[tuple[float, float]] = []
    l_tpu = LEG_LEN - (TPU_MOUTH_RECESS + 1.2) * s2
    min_xy = ARCH_INSET_CROWN + 1.5
    max_xy = l_tpu - min_xy
    for i in range(7):
        t = i / 6.0
        scallop_pull = SCALLOP_DEPTH * 4.0 * t * (1.0 - t) / s2
        px = min_xy + t * (max_xy - min_xy) - scallop_pull
        py = max_xy - t * (max_xy - min_xy) - scallop_pull
        pins.append((round(px, 3), round(py, 3)))
    pins.extend([(16.5, 16.5), (26.0, 15.0), (15.0, 26.0)])
    return pins


def _make_baby_support_pins() -> Part.Shape:
    h = PIN_TOP_Z - Z_PLA_TOP
    cones = [
        Part.makeCone(PIN_BASE_R, PIN_TIP_R, h, _v(px, py, Z_PLA_TOP))
        for px, py in get_baby_pin_xy_coords()
    ]
    fused = cones[0]
    for c in cones[1:]:
        fused = fused.fuse(c)
    return fused


def _build_single_corner() -> tuple[Part.Shape, Part.Shape, Part.Shape]:
    """Build one Left corner stay (origin at 0,0) returning (petg, tpu, pla)."""
    rivets = _make_rivet_anchors()

    w_petg_0 = _scalloped_corner_wire(0.0, 0.0, 0.0)
    w_petg_1 = _scalloped_corner_wire(0.0, 0.0, Z_L1)
    w_petg_3 = _scalloped_corner_wire(PETG_TOP_XY_INSET, 0.0, Z_PETG_TOP)
    petg_env = Part.Face(w_petg_0).extrude(_v(0, 0, Z_PETG_TOP))
    petg_l1 = Part.Face(w_petg_0).extrude(_v(0, 0, Z_L1))
    petg_l23 = Part.makeLoft([w_petg_1, w_petg_3], True, True).common(petg_env)
    petg = petg_l1.fuse(petg_l23).cut(rivets).removeSplitter()

    sections = [
        (Z_PETG_TOP,     1.20, TPU_MOUTH_RECESS),
        (Z_ARCH_BASE,    2.20, TPU_MOUTH_RECESS),
        (Z_ARCH_CROWN,   3.40, TPU_MOUTH_RECESS),
        (Z_TPU_SHOULDER, 5.20, TPU_MOUTH_RECESS + 0.80),
        (Z_TPU_PEAK,     8.50, TPU_MOUTH_RECESS + 5.00),
    ]
    tpu_wires = [_scalloped_corner_wire(xi, mr, z) for z, xi, mr in sections]
    tpu_env = Part.Face(tpu_wires[0]).extrude(_v(0, 0, Z_TPU_PEAK - Z_PETG_TOP))
    tpu_stages: list[Part.Shape] = []
    cur_env = tpu_env
    for i in range(len(tpu_wires) - 1):
        z_a = sections[i][0]
        stage_env = Part.Face(tpu_wires[i]).extrude(_v(0, 0, Z_TPU_PEAK - z_a)).common(cur_env)
        stage = Part.makeLoft([tpu_wires[i], tpu_wires[i + 1]], True, True).common(stage_env)
        tpu_stages.append(stage)
        cur_env = stage_env

    tpu_shell = tpu_stages[0]
    for st in tpu_stages[1:]:
        tpu_shell = tpu_shell.fuse(st)

    pocket_lower = _pocket_cavity_prism(SEAM_W, LEG_LEN + 8.0, INNER_CORNER_R, Z_PETG_TOP - 0.05, (Z_ARCH_BASE - Z_PETG_TOP) + 0.05)
    pw_0 = _pocket_wire(SEAM_W,           LEG_LEN + 8.0, INNER_CORNER_R,        Z_ARCH_BASE)
    pw_1 = _pocket_wire(ARCH_INSET_1,     LEG_LEN + 8.0, INNER_CORNER_R + 0.40, Z_ARCH_1)
    pw_2 = _pocket_wire(ARCH_INSET_2,     LEG_LEN + 8.0, INNER_CORNER_R + 0.90, Z_ARCH_2)
    pw_3 = _pocket_wire(ARCH_INSET_CROWN, LEG_LEN + 8.0, INNER_CORNER_R + 1.60, Z_ARCH_CROWN)
    pocket_vault = pocket_lower.fuse(Part.makeLoft([pw_0, pw_1], True, True))
    pocket_vault = pocket_vault.fuse(Part.makeLoft([pw_1, pw_2], True, True))
    pocket_vault = pocket_vault.fuse(Part.makeLoft([pw_2, pw_3], True, True)).removeSplitter()

    tpu = tpu_shell.cut(pocket_vault).fuse(rivets).removeSplitter()

    pla_sheet_raw = _pocket_cavity_prism(
        SEAM_W + PLA_XY_GAP, LEG_LEN + 4.0, INNER_CORNER_R - 0.40, Z_PETG_TOP, Z_PLA_TOP - Z_PETG_TOP
    )
    petg_top_clip = Part.Face(_scalloped_corner_wire(PETG_TOP_XY_INSET, 0.0, Z_PETG_TOP)).extrude(
        _v(0, 0, Z_PLA_TOP - Z_PETG_TOP)
    )
    pla_sheet = pla_sheet_raw.common(petg_top_clip).removeSplitter()

    petg_full_clip = petg_l1.fuse(petg_l23)
    tab_raw = _make_grounded_pull_tab_raw(0.0, Z_PLA_TOP)
    tab_grounded = tab_raw.cut(petg_full_clip).removeSplitter()
    tpu_keepout = _pocket_cavity_prism(SEAM_W + PLA_XY_GAP, LEG_LEN + 30.0, INNER_CORNER_R - 0.40, -1.0, 4.0)
    tab_clean = tab_grounded.common(tpu_keepout)

    pla = pla_sheet.fuse(tab_clean).fuse(_make_baby_support_pins()).removeSplitter()
    return petg, tpu, pla


def _mirror_x(shape: Part.Shape, axis_x: float) -> Part.Shape:
    """Mirror a shape cleanly across the plane x = axis_x."""
    m = shape.mirror(_v(axis_x, 0.0, 0.0), _v(1.0, 0.0, 0.0))
    return m


def _make_connecting_petg_ribbon() -> Part.Shape:
    """Build the super-thin 0.48 mm PETG strip (10 mm wide, feathered to 0.16 mm at y = 0) connecting L & R corners."""
    # Spans x = 44.0 .. TOTAL_BAR_LEN - 44.0 (overlaps smoothly into both 55 mm corner PETG bases!)
    x0 = 44.0
    x1 = TOTAL_BAR_LEN - 44.0
    # Cross-section in YZ plane extruded along X:
    #   (y=0, z=0) -> (y=RIBBON_W, z=0) -> (y=RIBBON_W, z=0.48) -> (y=1.20, z=0.48) -> (y=0, z=0.16) -> close
    # Exact match to the outer desk feather ramp on both corners!
    pts = [
        _v(x0, 0.0, 0.0),
        _v(x0, RIBBON_W, 0.0),
        _v(x0, RIBBON_W, Z_PETG_TOP),
        _v(x0, PETG_TOP_XY_INSET, Z_PETG_TOP),
        _v(x0, 0.0, Z_L1),
        _v(x0, 0.0, 0.0),
    ]
    face = Part.Face(Part.makePolygon(pts))
    return face.extrude(_v(x1 - x0, 0.0, 0.0))


def build_connected_edge_bar() -> tuple[Part.Shape, Part.Shape, Part.Shape, Part.Shape, Part.Shape]:
    """Build one complete 252 mm connected edge bar.

    Returns (petg_bar, tpu_left, tpu_right, pla_left, pla_right) so every individual
    solid is verified single-solid & watertight, and PETG is one continuous 259.4 mm bar!
    """
    petg_l, tpu_l, pla_l = _build_single_corner()
    mid_x = 0.5 * TOTAL_BAR_LEN
    petg_r = _mirror_x(petg_l, mid_x)
    tpu_r = _mirror_x(tpu_l, mid_x)
    pla_r = _mirror_x(pla_l, mid_x)

    ribbon = _make_connecting_petg_ribbon()
    # Subtract TPU and PLA solids from ribbon just in case (keeps 0.000 mm^3 overlap!)
    ribbon_clean = ribbon.cut(tpu_l).cut(tpu_r).cut(pla_l).cut(pla_r)
    petg_bar = petg_l.fuse(petg_r).fuse(ribbon_clean).removeSplitter()

    return petg_bar, tpu_l, tpu_r, pla_l, pla_r


def _mesh_shape(shape: Part.Shape) -> Mesh.Mesh:
    m = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.03, AngularDeflection=0.09, Relative=False)
    assert m.isSolid(), "Mesh is not watertight/solid"
    return m


def _audit_overhangs(
    mesh: Mesh.Mesh,
    support_solids: list[Part.Shape],
    max_overhang_deg: float = 55.0,
    micro_bridge_half_mm: float = 0.22,
) -> tuple[float, int]:
    sin_thresh = math.sin(math.radians(max_overhang_deg))
    pts, facets = mesh.Topology
    air_area = 0.0
    air_count = 0
    offsets = (
        (0.0, 0.0),
        (micro_bridge_half_mm, 0.0),
        (-micro_bridge_half_mm, 0.0),
        (0.0, micro_bridge_half_mm),
        (0.0, -micro_bridge_half_mm),
    )
    for i0, i1, i2 in facets:
        p0, p1, p2 = pts[i0], pts[i1], pts[i2]
        n = (p1 - p0).cross(p2 - p0)
        nlen = n.Length
        if nlen < 1e-12:
            continue
        if n.z / nlen >= -sin_thresh:
            continue
        cz = (p0.z + p1.z + p2.z) / 3.0
        if cz <= 0.04:
            continue
        cx = (p0.x + p1.x + p2.x) / 3.0
        cy = (p0.y + p1.y + p2.y) / 3.0
        supported = False
        for dx, dy in offsets:
            probe = _v(cx + dx, cy + dy, cz - 0.08)
            if any(s.isInside(probe, 1e-3, True) for s in support_solids):
                supported = True
                break
        if not supported:
            air_area += 0.5 * nlen
            air_count += 1
    return air_area, air_count


def _bed_contact_area(mesh: Mesh.Mesh) -> float:
    pts, facets = mesh.Topology
    area = 0.0
    for i0, i1, i2 in facets:
        p0, p1, p2 = pts[i0], pts[i1], pts[i2]
        if max(p0.z, p1.z, p2.z) <= 0.04:
            area += 0.5 * (p1 - p0).cross(p2 - p0).Length
    return area


def _mesh_to_object_xml(obj_id: int, uuid: str, mesh: Mesh.Mesh, center_xy: tuple[float, float], z0: float) -> str:
    pts, facets = mesh.Topology
    cx, cy = center_xy
    verts = "\n".join(
        f'     <vertex x="{p.x - cx:.6f}" y="{p.y - cy:.6f}" z="{p.z - z0:.6f}"/>'
        for p in pts
    )
    tris = "\n".join(
        f'     <triangle v1="{i0}" v2="{i1}" v3="{i2}"/>'
        for i0, i1, i2 in facets
    )
    return (
        f'  <object id="{obj_id}" p:UUID="{uuid}" type="model">\n'
        f'   <mesh>\n'
        f'    <vertices>\n{verts}\n    </vertices>\n'
        f'    <triangles>\n{tris}\n    </triangles>\n'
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


def write_u1_2bar_3mf(
    out_path: Path,
    petg_m: Mesh.Mesh,
    tpu_l_m: Mesh.Mesh,
    tpu_r_m: Mesh.Mesh,
    pla_l_m: Mesh.Mesh,
    pla_r_m: Mesh.Mesh,
) -> dict:
    """Write a 2-bar (Front + Back 252 mm edges) Snapmaker U1 .3mf with globally unique IDs."""
    bar_meshes = [
        ("PETG_Bar", 4, petg_m),
        ("TPU_Left", 3, tpu_l_m),
        ("TPU_Right", 3, tpu_r_m),
        ("PLA_Left", 1, pla_l_m),
        ("PLA_Right", 1, pla_r_m),
    ]
    all_pts = [p for _, _, m in bar_meshes for p in m.Topology[0]]
    min_x, max_x = min(p.x for p in all_pts), max(p.x for p in all_pts)
    min_y, max_y = min(p.y for p in all_pts), max(p.y for p in all_pts)
    cx = 0.5 * (min_x + max_x)
    cy = 0.5 * (min_y + max_y)
    z0 = min(p.z for p in all_pts)
    half_x = 0.5 * (max_x - min_x)
    half_y = 0.5 * (max_y - min_y)

    obj_files: dict[str, str] = {}
    main_objects_xml: list[str] = []
    build_items_xml: list[str] = []
    model_settings_objects: list[str] = []
    plate_instances_xml: list[str] = []
    assemble_items_xml: list[str] = []
    model_rels_entries: list[str] = []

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

    bed_bounds = []
    for idx, (tag, px, py) in enumerate(PLATE_BARS):
        # Verify strict Snapmaker U1 bed bounds: X ∈ [1.5, 269.5], Y ∈ [2.0, 205.0] (clear of prime tower at Y=214.5!)
        bx0, bx1 = px - half_x, px + half_x
        by0, by1 = py - half_y, py + half_y
        assert bx0 >= 2.0 and bx1 <= 269.0, f"{tag} X [{bx0:.2f}, {bx1:.2f}] exceeds U1 bed!"
        assert by0 >= 2.0 and by1 <= 205.0, f"{tag} Y [{by0:.2f}, {by1:.2f}] intrudes on prime tower!"
        bed_bounds.append({"bar": tag, "x_range_mm": [round(bx0, 2), round(bx1, 2)], "y_range_mm": [round(by0, 2), round(by1, 2)]})

        parent_id = 100 + idx + 1
        rel_path = f"3D/Objects/edge_bar_{tag.lower()}.model"
        p_path = "/" + rel_path

        sub_xmls = []
        comp_xmls = []
        parts_xml = []
        for v_idx, (part_name, ext, m) in enumerate(bar_meshes):
            sub_id = idx * len(bar_meshes) + v_idx + 1
            sub_xmls.append(
                _mesh_to_object_xml(sub_id, f"000{idx+1}000{v_idx+1}-81cb-4c03-9d28-80fed5dfa1dc", m, (cx, cy), z0)
            )
            comp_xmls.append(
                f'    <component p:path="{p_path}" objectid="{sub_id}" '
                f'p:UUID="00{parent_id}0{v_idx+1}-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>'
            )
            parts_xml.append(_part_xml(sub_id, f"{tag}_{part_name}", ext, v_idx))

        obj_files[rel_path] = _wrap_object_file(sub_xmls)
        main_objects_xml.append(
            f'  <object id="{parent_id}" p:UUID="00000{parent_id}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
            f'   <components>\n' + "\n".join(comp_xmls) + "\n"
            f'   </components>\n'
            f'  </object>'
        )

        tx = f"1 0 0 0 1 0 0 0 1 {px:.3f} {py:.3f} 0"
        build_items_xml.append(
            f'  <item objectid="{parent_id}" p:UUID="00001{parent_id}-b1ec-4553-aec9-835e5b724bb4" '
            f'transform="{tx}" printable="1"/>'
        )
        model_settings_objects.append(
            f'  <object id="{parent_id}">\n'
            f'    <metadata key="name" value="Campus_252mm_EdgeStay_R007_{tag}"/>\n'
            f'    <metadata key="extruder" value="4"/>\n'
            + "\n".join(parts_xml) + "\n"
            f'  </object>'
        )
        plate_instances_xml.append(
            f'    <model_instance>\n'
            f'      <metadata key="object_id" value="{parent_id}"/>\n'
            f'      <metadata key="instance_id" value="0"/>\n'
            f'      <metadata key="identify_id" value="{idx + 1}"/>\n'
            f'    </model_instance>'
        )
        assemble_items_xml.append(
            f'   <assemble_item object_id="{parent_id}" instance_id="0" transform="{tx}" offset="0 0 0" />'
        )
        model_rels_entries.append(
            f' <Relationship Target="{p_path}" Id="rel-{idx + 1}" '
            f'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        )

    main_model_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<model unit="millimeter" xml:lang="en-US" '
        'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
        'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021" '
        'xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06" '
        'requiredextensions="p">\n'
        ' <metadata name="Application">Snapmaker_Orca-2.4.1</metadata>\n'
        ' <metadata name="BambuStudio:3mfVersion">1</metadata>\n'
        ' <metadata name="Title">Kokuyo Campus Semi-B5 (252 mm) Connected Corner Stay Pair R007 — Snapmaker U1</metadata>\n'
        ' <resources>\n' + "\n".join(main_objects_xml) + "\n </resources>\n"
        ' <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'
        + "\n".join(build_items_xml) + "\n"
        ' </build>\n'
        '</model>\n'
    )

    model_settings_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<config>\n'
        + "\n".join(model_settings_objects) + "\n"
        '  <plate>\n'
        '    <metadata key="plater_id" value="1"/>\n'
        '    <metadata key="plater_name" value="Campus 252mm Connected Edge Stays R007 U1"/>\n'
        '    <metadata key="locked" value="false"/>\n'
        '    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
        '    <metadata key="filament_maps" value="1 2 3 4"/>\n'
        + "\n".join(plate_instances_xml) + "\n"
        '  </plate>\n'
        '  <assemble>\n'
        + "\n".join(assemble_items_xml) + "\n"
        '  </assemble>\n'
        '</config>\n'
    )

    with ZipFile(U1_TEMPLATE_3MF) as tpl:
        ps = json.loads(tpl.read("Metadata/project_settings.config").decode("utf-8"))

    ps["printer_model"] = "Snapmaker U1"
    ps["printer_settings_id"] = "Snapmaker U1 (0.4 nozzle)"
    ps["print_settings_id"] = "0.16mm Optimal @Snapmaker U1 (0.4 nozzle)"
    ps["layer_height"] = "0.16"
    ps["initial_layer_print_height"] = "0.16"
    ps["wall_loops"] = "2"
    ps["top_shell_layers"] = "4"
    ps["bottom_shell_layers"] = "3"
    ps["sparse_infill_density"] = "100%"
    ps["sparse_infill_pattern"] = "rectilinear"
    ps["enable_support"] = "0"
    ps["brim_type"] = "no_brim"
    ps["brim_width"] = "0"
    ps["interlocking_beam"] = "0"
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
            ps[k] = ["65", "65", "65", "65"]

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
        + "\n".join(model_rels_entries) + "\n"
        '</Relationships>\n'
    )

    with ZipFile(out_path, "w", compression=ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("3D/3dmodel.model", main_model_xml)
        zf.writestr("3D/_rels/3dmodel.model.rels", model_rels)
        for rel_path, xml_text in obj_files.items():
            zf.writestr(rel_path, xml_text)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)
        zf.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))

    return {"bar_bed_bounds": bed_bounds}


def verify_3mf_archive(path: Path) -> dict:
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    with ZipFile(path, "r") as zf:
        assert zf.testzip() is None
        names = set(zf.namelist())
        for req in ("3D/3dmodel.model", "3D/_rels/3dmodel.model.rels", "Metadata/model_settings.config", "Metadata/project_settings.config"):
            assert req in names

        all_obj_ids: list[str] = []
        sub_obj_zmins: dict[str, float] = {}
        for name in sorted(names):
            if name.endswith(".model"):
                root = ET.fromstring(zf.read(name))
                for obj in root.findall(".//m:object", ns):
                    oid = obj.attrib["id"]
                    all_obj_ids.append(oid)
                    verts = obj.findall(".//m:vertex", ns)
                    if verts:
                        sub_obj_zmins[oid] = min(float(v.attrib["z"]) for v in verts)

        assert len(all_obj_ids) == len(set(all_obj_ids))
        ms_root = ET.fromstring(zf.read("Metadata/model_settings.config"))
        part_ids = [p.attrib["id"] for p in ms_root.findall(".//part")]
        assert sorted(part_ids) == sorted(sub_obj_zmins.keys())
        for obj_el in ms_root.findall("./object"):
            pids = [p.attrib["id"] for p in obj_el.findall("./part")]
            assert abs(min(sub_obj_zmins[pid] for pid in pids)) < 1e-5

        ps = json.loads(zf.read("Metadata/project_settings.config"))
        assert ps["layer_height"] == "0.16"
        assert ps["initial_layer_print_height"] == "0.16"
        assert ps["interlocking_beam"] == "0"
        assert ps["enable_prime_tower"] == "1"
        assert ps["ooze_prevention"] == "1"
        assert ps["sparse_infill_pattern"] == "rectilinear"

    return {
        "unique_object_ids": len(all_obj_ids),
        "sub_mesh_count": len(sub_obj_zmins),
        "z_min_mm": min(sub_obj_zmins.values()),
        "layer_height": ps["layer_height"],
        "bed_temp_c": ps["textured_plate_temp"][0],
    }


def main() -> int:
    GEN_DIR.mkdir(parents=True, exist_ok=True)
    petg_bar, tpu_l, tpu_r, pla_l, pla_r = build_connected_edge_bar()

    for label, shape in (
        ("PETG_Bar", petg_bar),
        ("TPU_Left", tpu_l),
        ("TPU_Right", tpu_r),
        ("PLA_Left", pla_l),
        ("PLA_Right", pla_r),
    ):
        assert shape.isValid(), f"{label} B-Rep is invalid"
        assert len(shape.Solids) == 1, f"{label} has {len(shape.Solids)} solids"

    # Pairwise overlap & TPU-PLA 0.16 mm breakaway gap assertions
    for a_name, a_shp in (("PETG_Bar", petg_bar),):
        for b_name, b_shp in (("TPU_L", tpu_l), ("TPU_R", tpu_r), ("PLA_L", pla_l), ("PLA_R", pla_r)):
            ov = a_shp.common(b_shp).Volume
            assert ov < 1e-5, f"{a_name}/{b_name} overlap {ov:.6f}"
    assert tpu_l.common(pla_l).Volume < 1e-5
    assert tpu_r.common(pla_r).Volume < 1e-5

    d_l = tpu_l.distToShape(pla_l)[0]
    d_r = tpu_r.distToShape(pla_r)[0]
    assert min(d_l, d_r) >= 0.15, f"TPU-PLA gap too small: L={d_l:.4f}, R={d_r:.4f}"

    petg_m = _mesh_shape(petg_bar)
    tpu_l_m = _mesh_shape(tpu_l)
    tpu_r_m = _mesh_shape(tpu_r)
    pla_l_m = _mesh_shape(pla_l)
    pla_r_m = _mesh_shape(pla_r)

    all_solids = [petg_bar, tpu_l, tpu_r, pla_l, pla_r]
    oh_petg, _ = _audit_overhangs(petg_m, all_solids)
    oh_pla_l, _ = _audit_overhangs(pla_l_m, all_solids)
    oh_pla_r, _ = _audit_overhangs(pla_r_m, all_solids)
    assert oh_petg < 0.01, f"PETG overhang {oh_petg:.3f}"
    assert oh_pla_l < 0.01 and oh_pla_r < 0.01, f"PLA overhang L={oh_pla_l:.3f}, R={oh_pla_r:.3f}"

    fcstd_path = GEN_DIR / "notebook-corner-stay-r007.FCStd"
    doc = FreeCAD.newDocument("NotebookCornerStay_R007")
    for name, shp in (
        ("PETG_Connected_252mm_Bar", petg_bar),
        ("TPU95A_Left_Corner", tpu_l),
        ("TPU95A_Right_Corner", tpu_r),
        ("PLA_Left_Spacer_Pins", pla_l),
        ("PLA_Right_Spacer_Pins", pla_r),
    ):
        obj = doc.addObject("Part::Feature", name)
        obj.Shape = shp
    doc.recompute()
    doc.saveAs(str(fcstd_path))
    FreeCAD.closeDocument(doc.Name)
    with ZipFile(fcstd_path, "r") as zf:
        assert zf.testzip() is None
        assert "Document.xml" in zf.namelist()

    # Write combined STLs for inspection / external slicers
    petg_m.write(str(GEN_DIR / "notebook-corner-stay-petg.stl"))
    tpu_comb = Mesh.Mesh(tpu_l_m)
    tpu_comb.addMesh(tpu_r_m)
    tpu_comb.write(str(GEN_DIR / "notebook-corner-stay-tpu.stl"))
    pla_comb = Mesh.Mesh(pla_l_m)
    pla_comb.addMesh(pla_r_m)
    pla_comb.write(str(GEN_DIR / "notebook-corner-stay-pla-release.stl"))

    threemf_path = GEN_DIR / "notebook-corner-stay-252mm-pair-u1.3mf"
    plate_info = write_u1_2bar_3mf(threemf_path, petg_m, tpu_l_m, tpu_r_m, pla_l_m, pla_r_m)
    tmf_report = verify_3mf_archive(threemf_path)

    report = {
        "revision": "r007",
        "target_notebook": "Kokuyo Campus Semi-B5 (JIS S 5504 6号, 179 x 252 mm, ノ-3CBN-Y)",
        "dimensions_mm": {
            "notebook_edge_mm": NOTEBOOK_EDGE_MM,
            "inner_pocket_span_mm": INNER_SPAN_MM,
            "outer_bar_length_mm": TOTAL_BAR_LEN,
            "connecting_ribbon_width_mm": RIBBON_W,
            "connecting_ribbon_thickness_mm": Z_PETG_TOP,
            "corner_leg_mm": LEG_LEN,
            "peak_height_mm": Z_TPU_PEAK,
            "tpu_pla_pin_breakaway_gap_mm": round(min(d_l, d_r), 4),
        },
        "volumes_mm3_per_bar": {
            "petg_bar": round(petg_bar.Volume, 2),
            "tpu_both_corners": round(tpu_l.Volume + tpu_r.Volume, 2),
            "pla_both_spacers": round(pla_l.Volume + pla_r.Volume, 2),
            "bar_after_peel": round(petg_bar.Volume + tpu_l.Volume + tpu_r.Volume, 2),
        },
        "air_overhang_gt55deg_mm2": {
            "petg_bar": round(oh_petg, 3),
            "pla_left": round(oh_pla_l, 3),
            "pla_right": round(oh_pla_r, 3),
        },
        "plate_layout": plate_info,
        "threemf_audit": tmf_report,
    }
    (GEN_DIR / "audit-report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
