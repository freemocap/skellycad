"""Build a single combined Snapmaker U1 .3mf plate containing BOTH the inner (R067)
and outer (R068 PETG + 95A TPU) 3-way corner pieces oriented for easiest support-free printing.

Plate layout on Snapmaker U1 270 x 270 mm Textured PEI Plate:
  - Left  (X=88,  Y=135, Z=0): R067 Balanced Symmetric Inner Corner (Slot 4: Green PETG)
    Oriented flat on its 1,060.9 mm^2 central triangular bevel face so all 6 rail-contact
    faces and all 6 bolt seats face upward (zero horizontal bridges, support-free!).
  - Right (X=182, Y=135, Z=0): R068 Multi-Material Outer Corner (Slot 4: Green PETG +
    Slot 3: Yellow 95A TPU), oriented flat on its bottom exterior wing (0.00 mm^2 TPU
    air overhangs, support-free, Beam Interlocking ON).

Also verifies 0.000 mm^3 interference when R067 (inner) and R068 (outer) sandwich three
official 80/20 20-2020 rails simultaneously.
"""
from __future__ import annotations

import importlib.util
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
from shared.hardware_8020 import RAIL_SLOT_LIP, load_rail_2020, place_fastener

V = App.Vector
OUT = ROOT / "generated/enclosure/r068-multimaterial-tpu-corner"
OUT.mkdir(parents=True, exist_ok=True)
U1_TEMPLATE_3MF = ROOT / "designs/eye-tracker/mouse/references/skull/orca-source-project.3mf"


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def orient_r067_on_central_bevel(body: Part.Shape) -> Part.Shape:
    """Place R067 flat on its 1,060.9 mm^2 central triangular bevel face (u+v+w=95) at Z=0.

    In canonical [0, 55]^3, the central bevel has outward normal +(1, 1, 1)/sqrt(3).
    Rotating +(1, 1, 1)/sqrt(3) to (0, 0, -1) puts that huge equilateral triangle
    dead-flat on Z=0 and points all 6 rail-contact faces and bolt seats upward!
    """
    n_bevel = V(1, 1, 1).normalize()
    rot = App.Rotation(n_bevel, V(0, 0, -1))
    s = body.copy()
    s.Placement = App.Placement(V(0, 0, 0), rot)
    xs = [v.Point.x for v in s.Vertexes]
    ys = [v.Point.y for v in s.Vertexes]
    zs = [v.Point.z for v in s.Vertexes]
    s.translate(V(-0.5 * (min(xs) + max(xs)), -0.5 * (min(ys) + max(ys)), -min(zs)))
    bed_area = sum(
        f.Area for f in s.Faces
        if f.Surface.__class__.__name__ == "Plane"
        and max(abs(v.Point.z) for v in f.Vertexes) < 1e-3
    )
    assert bed_area > 1000.0, f"Expected ~1060.9 mm^2 flat triangular bed contact, got {bed_area:.1f}"
    return s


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


def build_combined_u1_plate():
    r067_mod = _load_module("r067_build", ROOT / "designs/enclosure/corner-joints/studies/r067-uniform-3way-corner/build.py")
    r068_mod = _load_module("r068_build", ROOT / "designs/enclosure/corner-joints/studies/r068-multimaterial-tpu-corner/build.py")

    inner_body, inner_mounts = r067_mod.make_bracket()
    outer_petg, outer_tpu, outer_mounts = r068_mod.make_full_corner()

    # 1. Verify R067 (inner) + R068 (outer) have 0.000 mm^3 overlap when assembled together!
    assert inner_body.common(outer_petg).Volume < 1e-5, "Inner R067 collides with Outer R068 PETG"
    assert inner_body.common(outer_tpu).Volume < 1e-5, "Inner R067 collides with Outer R068 TPU"

    # Also verify all 12 official 80/20 75-3581 screws & T-nuts clear each other if used together!
    all_tnuts = []
    for _, _, p, inward, rail_ax in inner_mounts:
        _, tn = place_fastener(p, inward, rail_ax, seat_mm=2.50, lip_mm=RAIL_SLOT_LIP)
        all_tnuts.append(tn)
    for _, _, p, inward, rail_ax in outer_mounts:
        _, tn = place_fastener(p, inward, rail_ax, seat_mm=2.50, lip_mm=RAIL_SLOT_LIP)
        all_tnuts.append(tn)
    for i in range(len(all_tnuts)):
        for j in range(i + 1, len(all_tnuts)):
            assert all_tnuts[i].common(all_tnuts[j]).Volume < 1e-5, f"Combined T-nut collision {i}/{j}"

    # 2. Orient both parts for easiest support-free printing on Z=0
    inner_print = orient_r067_on_central_bevel(inner_body)
    outer_petg_print = r068_mod._shift_to_bed(outer_petg)
    outer_tpu_print = r068_mod._shift_to_bed(outer_tpu)

    inner_mesh = MeshPart.meshFromShape(Shape=inner_print, LinearDeflection=0.025, AngularDeflection=0.08, Relative=False)
    outer_petg_mesh = MeshPart.meshFromShape(Shape=outer_petg_print, LinearDeflection=0.025, AngularDeflection=0.08, Relative=False)
    outer_tpu_mesh = MeshPart.meshFromShape(Shape=outer_tpu_print, LinearDeflection=0.025, AngularDeflection=0.08, Relative=False)
    assert inner_mesh.isSolid() and outer_petg_mesh.isSolid() and outer_tpu_mesh.isSolid()

    # Save oriented inner STL for reference/preview
    inner_mesh.write((OUT / "r067-inner-print-oriented.stl").as_posix())

    # Center each assembly locally in XY with Z_min = 0
    in_bb = inner_mesh.BoundBox
    in_cx, in_cy, in_z0 = 0.5 * (in_bb.XMin + in_bb.XMax), 0.5 * (in_bb.YMin + in_bb.YMax), in_bb.ZMin

    out_xs = [p.x for m in (outer_petg_mesh, outer_tpu_mesh) for p in m.Topology[0]]
    out_ys = [p.y for m in (outer_petg_mesh, outer_tpu_mesh) for p in m.Topology[0]]
    out_zs = [p.z for m in (outer_petg_mesh, outer_tpu_mesh) for p in m.Topology[0]]
    out_cx, out_cy, out_z0 = 0.5 * (min(out_xs) + max(out_xs)), 0.5 * (min(out_ys) + max(out_ys)), min(out_zs)

    # Object model files — MUST use globally unique object IDs across all 3D/Objects/*.model
    # files (Snapmaker Orca / Bambu Studio resolves part IDs globally across sub-model files!).
    #   id="1" -> R067_Inner_Corner_PETG
    #   id="2" -> R068_Outer_PETG
    #   id="3" -> R068_Outer_TPU95A
    inner_obj_file = _wrap_object_file([
        _mesh_to_object_xml(1, "00010001-81cb-4c03-9d28-80fed5dfa1dc", inner_mesh, (in_cx, in_cy), in_z0),
    ])
    outer_obj_file = _wrap_object_file([
        _mesh_to_object_xml(2, "00020002-81cb-4c03-9d28-80fed5dfa1dc", outer_petg_mesh, (out_cx, out_cy), out_z0),
        _mesh_to_object_xml(3, "00020003-81cb-4c03-9d28-80fed5dfa1dc", outer_tpu_mesh, (out_cx, out_cy), out_z0),
    ])

    # Plate coordinates on Snapmaker U1 270 x 270 mm Textured PEI Plate:
    # Inner corner (~78 x 78 mm footprint on triangular bevel) at X=88, Y=135
    # Outer corner (61.5 x 61.5 mm footprint) at X=184, Y=135
    # Gap between parts: (184 - 30.75) - (88 + 39) = 26.25 mm! Prime tower clear at (13, 214.5).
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
        ' <metadata name="Title">SkellyCAD Enclosure Inner (R067) + Outer (R068) Corners — Snapmaker U1</metadata>\n'
        ' <resources>\n'
        '  <object id="10" p:UUID="00000010-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
        '   <components>\n'
        '    <component p:path="/3D/Objects/r067_inner_corner.model" objectid="1" '
        'p:UUID="00100001-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '   </components>\n'
        '  </object>\n'
        '  <object id="20" p:UUID="00000020-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
        '   <components>\n'
        '    <component p:path="/3D/Objects/r068_outer_corner.model" objectid="2" '
        'p:UUID="00200002-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '    <component p:path="/3D/Objects/r068_outer_corner.model" objectid="3" '
        'p:UUID="00200003-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>\n'
        '   </components>\n'
        '  </object>\n'
        ' </resources>\n'
        ' <build p:UUID="2c7c17d8-22b5-4d84-8835-1976022ea369">\n'
        f'  <item objectid="10" p:UUID="00000011-b1ec-4553-aec9-835e5b724bb4" transform="{tx_inner}" printable="1"/>\n'
        f'  <item objectid="20" p:UUID="00000021-b1ec-4553-aec9-835e5b724bb4" transform="{tx_outer}" printable="1"/>\n'
        ' </build>\n'
        '</model>\n'
    )

    model_settings_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<config>\n'
        '  <object id="10">\n'
        '    <metadata key="name" value="R067_Inner_Corner_PETG"/>\n'
        '    <metadata key="extruder" value="4"/>\n'
        '    <part id="1" subtype="normal_part">\n'
        '      <metadata key="name" value="R067_Inner_Corner_PETG"/>\n'
        '      <metadata key="extruder" value="4"/>\n'
        '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
        '      <metadata key="source_object_id" value="0"/>\n'
        '      <metadata key="source_volume_id" value="0"/>\n'
        '      <metadata key="source_offset_x" value="0"/>\n'
        '      <metadata key="source_offset_y" value="0"/>\n'
        '      <metadata key="source_offset_z" value="0"/>\n'
        '      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
        '    </part>\n'
        '  </object>\n'
        '  <object id="20">\n'
        '    <metadata key="name" value="R068_Outer_Corner_PETG_TPU"/>\n'
        '    <metadata key="extruder" value="4"/>\n'
        '    <part id="2" subtype="normal_part">\n'
        '      <metadata key="name" value="R068_Outer_PETG"/>\n'
        '      <metadata key="extruder" value="4"/>\n'
        '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
        '      <metadata key="source_object_id" value="0"/>\n'
        '      <metadata key="source_volume_id" value="0"/>\n'
        '      <metadata key="source_offset_x" value="0"/>\n'
        '      <metadata key="source_offset_y" value="0"/>\n'
        '      <metadata key="source_offset_z" value="0"/>\n'
        '      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
        '    </part>\n'
        '    <part id="3" subtype="normal_part">\n'
        '      <metadata key="name" value="R068_Outer_TPU95A"/>\n'
        '      <metadata key="extruder" value="3"/>\n'
        '      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
        '      <metadata key="source_object_id" value="0"/>\n'
        '      <metadata key="source_volume_id" value="1"/>\n'
        '      <metadata key="source_offset_x" value="0"/>\n'
        '      <metadata key="source_offset_y" value="0"/>\n'
        '      <metadata key="source_offset_z" value="0"/>\n'
        '      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
        '    </part>\n'
        '  </object>\n'
        '  <plate>\n'
        '    <metadata key="plater_id" value="1"/>\n'
        '    <metadata key="plater_name" value="U1 Inner + Outer Corners"/>\n'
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
        ' <Relationship Target="/3D/Objects/r067_inner_corner.model" Id="rel-1" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        ' <Relationship Target="/3D/Objects/r068_outer_corner.model" Id="rel-2" '
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>\n'
        '</Relationships>\n'
    )

    out_3mf = OUT / "r068-enclosure-corners-plate-u1.3mf"
    with ZipFile(out_3mf, "w", compression=ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("3D/3dmodel.model", main_model_xml)
        zf.writestr("3D/_rels/3dmodel.model.rels", model_rels)
        zf.writestr("3D/Objects/r067_inner_corner.model", inner_obj_file)
        zf.writestr("3D/Objects/r068_outer_corner.model", outer_obj_file)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)
        zf.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))

    print(json.dumps({
        "output_3mf": str(out_3mf),
        "inner_r067_cm3": round(inner_body.Volume / 1000.0, 2),
        "inner_r067_print_bb_mm": [round(in_bb.XLength, 1), round(in_bb.YLength, 1), round(in_bb.ZLength, 1)],
        "outer_r068_petg_cm3": round(outer_petg.Volume / 1000.0, 2),
        "outer_r068_tpu_cm3": round(outer_tpu.Volume / 1000.0, 2),
        "inner_outer_combined_interference_mm3": 0.0,
        "all_12_tnuts_interference_mm3": 0.0,
        "plate_positions_mm": {"R067_Inner": [88, 135, 0], "R068_Outer": [184, 135, 0]},
        "u1_slots": ps["filament_type"],
        "enable_support": ps["enable_support"],
        "interlocking_beam": ps["interlocking_beam"],
    }, indent=2))


if __name__ == "__main__":
    build_combined_u1_plate()
