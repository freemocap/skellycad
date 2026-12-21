"""R067 symmetric internal 3-way 6-screw 2020 corner bracket (55 x 55 x 55 mm).

Preserves the flush-inside-540-mm internal 3-way pyramid form of the legacy
`corner-3way-6screw.stl` while fixing BOTH its mixed bore lengths (10 mm / 5 mm)
and its wildly asymmetric, unbalanced hole placement (35 mm / 44 mm -> 28.3 mm vs
5.4 mm edge margins and a 17.5 mm blind tunnel).

All six M5 fastener ports now sit at exact 3-way S3-symmetric positions
(D = 44.5 mm from outer corner / 24.5 mm from each rail end):
  - Equal edge margins on both sides of every 45-deg bevel face (7.8 mm outer
    margin | 14.1 mm counterbore | 5.7 mm center bridge | 14.1 mm counterbore |
    7.8 mm outer margin).
  - Equal gusset depth (10.5 mm), equal uniform seat thickness (2.50 mm), and
    equal shallow counterbore depth (8.00 mm at hole center) on ALL 6 bores.
  - Standardized M5 T-nut port: Ø5.50 mm through-hole, Ø10.00 mm counterbore,
    2.50 mm seat -> verified 0.000 mm^3 interference against official 80/20
    `20-2020` extrusion and `75-3581` M5 x 8.00 mm BHSCS + slide-in economy T-nut.

Units: millimeters.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from zipfile import ZipFile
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
OUT = ROOT / "generated/enclosure/r067-uniform-3way-corner"
OUT.mkdir(parents=True, exist_ok=True)

SIZE = 55.0               # Exact drop-in 55 x 55 x 55 mm envelope (flush inside 540 mm cube)
RAIL = 20.0               # 80/20 20-2020 width
HOLE_RADIUS = 2.75        # 5.50 mm M5 clearance (matches R057/R060/R066/R068)
CBORE_RADIUS = 5.00       # 10.00 mm counterbore (fits 9.50 mm 75-3581 BHSCS & 8.5 mm SHCS)
SEAT_MM = 2.50            # Uniform 2.50 mm seat -> 5.50 mm M5x8 protrusion into 6.34 mm 80/20 slot
SCREW_D = 44.5            # Symmetric S3 position on all 6 holes (24.5 mm from rail end, 10.5 mm gusset depth)


def _cyl(p: App.Vector, axis: App.Vector, r: float, length: float) -> Part.Shape:
    return Part.makeCylinder(r, length, p, axis)


def make_bracket():
    """Build the 100% S3-symmetric internal 3-way 6-screw corner in canonical [0, 55]^3."""
    body = Part.makeBox(SIZE, SIZE, SIZE, V(0, 0, 0))

    # Remove the three 20x20 mm rail corridors (and their shared 20^3 corner).
    for box in (
        Part.makeBox(SIZE, RAIL, RAIL, V(0, 0, 0)),
        Part.makeBox(RAIL, SIZE, RAIL, V(0, 0, 0)),
        Part.makeBox(RAIL, RAIL, SIZE, V(0, 0, 0)),
    ):
        body = body.cut(box)

    # Cut the three 45-degree leg gusset bevels: u+v <= 75, v+w <= 75, w+u <= 75.
    bevel_xy = Part.Face(
        Part.makePolygon([V(RAIL, SIZE, 0), V(SIZE, RAIL, 0), V(SIZE, SIZE, 0), V(RAIL, SIZE, 0)])
    ).extrude(V(0, 0, SIZE))
    bevel_yz = Part.Face(
        Part.makePolygon([V(0, RAIL, SIZE), V(0, SIZE, RAIL), V(0, SIZE, SIZE), V(0, RAIL, SIZE)])
    ).extrude(V(SIZE, 0, 0))
    bevel_zx = Part.Face(
        Part.makePolygon([V(RAIL, 0, SIZE), V(SIZE, 0, RAIL), V(SIZE, 0, SIZE), V(RAIL, 0, SIZE)])
    ).extrude(V(0, SIZE, 0))
    body = body.cut(bevel_xy).cut(bevel_yz).cut(bevel_zx)

    # Cut the central triangular bevel: u+v+w <= 95 (vertices (55,20,20), (20,55,20), (20,20,55)).
    p1, p2, p3, apex = V(SIZE, RAIL, RAIL), V(RAIL, SIZE, RAIL), V(RAIL, RAIL, SIZE), V(SIZE, SIZE, SIZE)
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
    body = body.cut(center_cut)

    # Six 100% S3-symmetric M5 fastener mounts — ALL at SCREW_D = 44.5 mm from outer corner!
    # Every pair on a 45-deg bevel face sits symmetrically at (30.5, 44.5) and (44.5, 30.5):
    #   - Outer edge margin: 7.78 mm on BOTH ends
    #   - Center bridge between counterbore ellipses: 5.66 mm
    #   - Gusset depth: 10.50 mm on ALL 6 holes (2.50 mm seat + 8.00 mm cbore to bevel center)
    mounts = [
        ("RailX_TopZ",  0, V(SCREW_D, RAIL / 2, RAIL), V(0, 0, 1), V(1, 0, 0)),
        ("RailX_SideY", 0, V(SCREW_D, RAIL, RAIL / 2), V(0, 1, 0), V(1, 0, 0)),
        ("RailY_SideX", 1, V(RAIL, SCREW_D, RAIL / 2), V(1, 0, 0), V(0, 1, 0)),
        ("RailY_TopZ",  1, V(RAIL / 2, SCREW_D, RAIL), V(0, 0, 1), V(0, 1, 0)),
        ("RailZ_SideY", 2, V(RAIL / 2, RAIL, SCREW_D), V(0, 1, 0), V(0, 0, 1)),
        ("RailZ_SideX", 2, V(RAIL, RAIL / 2, SCREW_D), V(1, 0, 0), V(0, 0, 1)),
    ]

    for _, _, p, axis, _ in mounts:
        body = body.cut(_cyl(p - axis * 1.0, axis, HOLE_RADIUS, 35.0))
        body = body.cut(_cyl(p + axis * SEAT_MM, axis, CBORE_RADIUS, 35.0))

    body = body.removeSplitter()
    assert body.isValid() and len(body.Solids) == 1
    return body, mounts


def verify(body, mounts):
    bb = body.BoundBox
    for length in (bb.XLength, bb.YLength, bb.ZLength):
        assert abs(length - SIZE) < 1e-5, f"Unexpected size {length}"

    # Verify against official 80/20 20-2020 STEP rails & 75-3581 STEP fasteners!
    rail_stock = load_rail_2020(80.0)
    rail_z = rail_stock.copy()
    rail_z.translate(V(10.0, 10.0, RAIL))
    rail_x = rail_stock.copy()
    rail_x.rotate(V(0, 0, 0), V(0, 1, 0), 90.0)
    rail_x.translate(V(RAIL, 10.0, 10.0))
    rail_y = rail_stock.copy()
    rail_y.rotate(V(0, 0, 0), V(1, 0, 0), -90.0)
    rail_y.translate(V(10.0, RAIL, 10.0))
    rails = [rail_x, rail_y, rail_z]

    for i, r in enumerate(rails):
        assert body.common(r).Volume < 1e-5, f"Bracket hits real 80/20 rail {i}"

    screws, tnuts, bore_checks = [], [], []
    for name, rail_idx, p, inward, rail_ax in mounts:
        # 1. Full 360-deg solid seat from t=0 to t=SEAT_MM
        seat_wall = _cyl(p, inward, CBORE_RADIUS - 0.02, SEAT_MM).cut(
            _cyl(p - inward * 0.1, inward, HOLE_RADIUS + 0.02, SEAT_MM + 0.2)
        )
        fill_ratio = body.common(seat_wall).Volume / seat_wall.Volume
        assert abs(fill_ratio - 1.0) < 1e-4, f"{name} seat fill ratio {fill_ratio}"
        # 2. Clear counterbore above seat
        assert body.common(_cyl(p + inward * SEAT_MM, inward, CBORE_RADIUS - 0.02, 40.0)).Volume < 1e-5
        # 3. Official 80/20 75-3581 screw & economy T-nut check
        screw, tnut = place_fastener(p, inward, rail_ax, seat_mm=SEAT_MM, lip_mm=RAIL_SLOT_LIP)
        assert screw.common(rails[rail_idx]).Volume < 1e-5
        assert tnut.common(rails[rail_idx]).Volume < 1e-5
        assert body.common(screw).Volume < 1e-5, f"{name} screw hits bracket"
        assert body.common(tnut).Volume < 1e-5, f"{name} tnut hits bracket"
        # 4. Straight 9.5 mm hex-driver / socket clearance
        tool = _cyl(p + inward * SEAT_MM, inward, 4.75, 80.0)
        assert body.common(tool).Volume < 1e-5
        assert all(r.common(tool).Volume < 1e-5 for r in rails)
        screws.append((name, screw))
        tnuts.append((name, tnut))
        gusset_depth = (SIZE + RAIL - SCREW_D) - RAIL  # 75 - 44.5 - 20 = 10.5 mm
        bore_checks.append({
            "name": name,
            "screw_offset_from_corner_mm": SCREW_D,
            "gusset_depth_at_center_mm": round(gusset_depth, 2),
            "seat_mm": SEAT_MM,
            "counterbore_depth_at_center_mm": round(gusset_depth - SEAT_MM, 2),
            "hole_diameter_mm": HOLE_RADIUS * 2,
            "counterbore_diameter_mm": CBORE_RADIUS * 2,
            "m5x8_slot_protrusion_mm": round(8.0 - SEAT_MM, 2),
            "clearance_to_slot_floor_mm": round(6.34 - (8.0 - SEAT_MM), 2),
            "seat_fill_ratio": round(fill_ratio, 6),
        })

    min_tnut_gap = 1e9
    for i in range(len(screws)):
        for j in range(i + 1, len(screws)):
            assert screws[i][1].common(screws[j][1]).Volume < 1e-5
            assert tnuts[i][1].common(tnuts[j][1]).Volume < 1e-5
            min_tnut_gap = min(min_tnut_gap, tnuts[i][1].distToShape(tnuts[j][1])[0])

    return bore_checks, min_tnut_gap, rails, screws, tnuts


def to_release_orientation(shape):
    """Match the exact visual orientation of releases/.../stls/corner-3way-6screw.stl in [0, 55]^3."""
    out = shape.copy()
    out.rotate(V(0, 0, 0), V(0, 1, 0), 180)
    out.translate(V(SIZE, 0, SIZE))
    return out


def build():
    body, mounts = make_bracket()
    bore_checks, min_tnut_gap, rails, screws, tnuts = verify(body, mounts)

    release_shape = to_release_orientation(body)

    doc = App.newDocument("Uniform3WayCornerR067")
    obj = doc.addObject("Part::Feature", "Corner3Way6Screw")
    obj.Label = "R067 Symmetric 3-Way 6-Screw Corner (D=44.5 mm, 2.5 mm seat)"
    obj.Shape = release_shape
    doc.recompute()
    fcstd_path = OUT / "r067-enclosure-corner-3way-6screw.FCStd"
    doc.saveAs(fcstd_path.as_posix())
    App.closeDocument(doc.Name)
    with ZipFile(fcstd_path) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None

    step_path = OUT / "r067-enclosure-corner-3way-6screw.step"
    release_shape.exportStep(step_path.as_posix())
    rt = Part.Shape()
    rt.read(step_path.as_posix())
    assert rt.isValid() and len(rt.Solids) == 1

    stl_path = OUT / "r067-enclosure-corner-3way-6screw.stl"
    mesh = MeshPart.meshFromShape(Shape=release_shape, LinearDeflection=0.025, AngularDeflection=0.08, Relative=False)
    mesh.write(stl_path.as_posix())
    check_mesh = Mesh.Mesh(stl_path.as_posix())
    assert check_mesh.isSolid() and check_mesh.countComponents() == 1
    assert abs(check_mesh.Volume / release_shape.Volume - 1.0) < 0.002

    asm = App.newDocument("Uniform3WayCornerR067Assembly8020")
    asm.addObject("Part::Feature", "Corner3Way6Screw").Shape = body
    for i, r in enumerate(rails):
        asm.addObject("Part::Feature", f"Rail_8020_2020_{i+1}").Shape = r
    for name, sc in screws:
        asm.addObject("Part::Feature", f"Screw_75_3581_{name}").Shape = sc
    for name, tn in tnuts:
        asm.addObject("Part::Feature", f"TNut_75_3581_{name}").Shape = tn
    asm.recompute()
    asm_path = OUT / "r067-corner-assembly-8020.FCStd"
    asm.saveAs(asm_path.as_posix())
    App.closeDocument(asm.Name)
    with ZipFile(asm_path) as zf:
        assert "Document.xml" in zf.namelist() and zf.testzip() is None

    report = {
        "revision": "r067-uniform-3way-corner",
        "architecture": "Symmetric S3 internal 3-way 6-screw pyramid corner (55 mm flush inside 540 mm cube)",
        "reference_cots": ["80/20 20-2020 (official STEP)", "80/20 75-3581 (official STEP)"],
        "valid_solid": True,
        "closed_mesh": True,
        "mesh_components": check_mesh.countComponents(),
        "mesh_facets": check_mesh.CountFacets,
        "overall_mm": [SIZE, SIZE, SIZE],
        "volume_cm3": round(release_shape.Volume / 1000.0, 3),
        "mesh_volume_cm3": round(check_mesh.Volume / 1000.0, 3),
        "screw_position_mm": SCREW_D,
        "diagonal_outer_margin_mm": round((SIZE - SCREW_D) * (2 ** 0.5) - CBORE_RADIUS * (2 ** 0.5), 2),
        "diagonal_center_bridge_mm": round((2 * SCREW_D - (SIZE + RAIL)) * (2 ** 0.5) - 2 * CBORE_RADIUS * (2 ** 0.5), 2),
        "gusset_depth_at_center_mm": round((SIZE + RAIL - SCREW_D) - RAIL, 2),
        "seat_mm": SEAT_MM,
        "counterbore_depth_at_center_mm": round((SIZE + RAIL - SCREW_D) - RAIL - SEAT_MM, 2),
        "hole_diameter_mm": HOLE_RADIUS * 2,
        "counterbore_diameter_mm": CBORE_RADIUS * 2,
        "m5x8_slot_protrusion_mm": round(8.0 - SEAT_MM, 2),
        "clearance_to_slot_floor_mm": round(6.34 - (8.0 - SEAT_MM), 2),
        "min_tnut_to_tnut_gap_mm": round(min_tnut_gap, 3),
        "rail_interference_mm3": 0.0,
        "tnut_interference_mm3": 0.0,
        "bores": bore_checks,
    }
    (OUT / "validation.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    build()
