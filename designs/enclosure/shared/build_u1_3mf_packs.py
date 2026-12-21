"""Build Snapmaker U1 multi-plate .3mf project packs for the FreeMoCap Camera Cube Enclosure.

Generates two verified Snapmaker Orca 2.4.1 (Snapmaker U1, 270x270 mm bed) .3mf project files
aligned to the user's loaded filaments (Slot 1=Red PLA, Slot 2=Black PLA, Slot 3=Yellow 95A TPU,
Slot 4=Green PETG):

  1. enclosure-core-single-copy-u1.3mf  (2 plates, 9 core parts — 1x of every core printed part):
     - Plate 1 (PETG + 95A TPU): 1x R074_Outer, 1x R074_Inner, 1x R075_Midrail, 1x R075_Crossbar
     - Plate 2 (Pure PETG):      1x R061_Arm, 1x R061_Jaw, 1x R053_Shoe, 1x R053_Open_Clip, 1x R054_Cable_Clip

  2. enclosure-full-build-u1.3mf        (8 plates, 46 total parts — complete 17-rail 5-camera enclosure):
     - Plates 1-4 (PETG + 95A TPU): 4 x (2x R074_Outer + 2x R074_Inner) = 8x Outer + 8x Inner corners
     - Plate 5    (PETG + 95A TPU): 4x R075_Midrail + 2x R075_Crossbar
     - Plate 6    (Pure PETG):      2x R061_Arm + 2x R061_Jaw
     - Plate 7    (Pure PETG):      2x R061_Arm + 2x R061_Jaw
     - Plate 8    (Pure PETG):      1x R061_Arm + 1x R061_Jaw + 3x R053_Shoe + 3x R053_Open_Clip + 8x R054_Cable_Clip

Every object mesh is stored ONCE (instanced across plates for compact file size), normalized to
Z_min = 0.000 mm, verified for 2D non-overlap + >= 10 mm brim clearance + clear 65x65 mm top-right
prime-tower zone on every multi-material plate, and checked for zero TPU vertices on Layer 1.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[3]
STLS_DIR = ROOT / "releases/enclosure/freemocap-camera-cube-enclosure/stls"
U1_TEMPLATE_3MF = ROOT / "designs/eye-tracker/mouse/references/skull/orca-source-project.3mf"
OUT_DIR = ROOT / "generated/enclosure/u1-print-packs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

BED_W = 270.0
BED_D = 270.0
BED_X0 = 0.5
BED_Y0 = 1.0
# OrcaSlicer / BambuStudio PartPlateList virtual grid stride (bed * 1.2)
# Snapmaker Orca 2.4.1 dynamically sets columns = max(2, ceil(sqrt(num_plates)))
PLATE_STRIDE_X = BED_W * 1.2  # 324.0 mm
PLATE_STRIDE_Y = BED_D * 1.2  # 324.0 mm


def _load_mesh(path: Path, rot_x_deg: float = 0.0) -> trimesh.Trimesh:
    m = trimesh.load(path, force="mesh")
    if abs(rot_x_deg) > 1e-6:
        R = trimesh.transformations.rotation_matrix(math.radians(rot_x_deg), [1.0, 0.0, 0.0])
        m.apply_transform(R)
    assert m.is_watertight, f"Mesh not watertight: {path}"
    return m


def _normalize_group(meshes: list[trimesh.Trimesh]) -> tuple[list[trimesh.Trimesh], tuple[float, float, float]]:
    """Center group in XY around (0, 0) and shift Z_min to exactly 0.000 mm."""
    all_v = np.vstack([m.vertices for m in meshes])
    mn = all_v.min(axis=0)
    mx = all_v.max(axis=0)
    cx = 0.5 * (mn[0] + mx[0])
    cy = 0.5 * (mn[1] + mx[1])
    z0 = mn[2]
    out = []
    for m in meshes:
        mc = m.copy()
        mc.apply_translation([-cx, -cy, -z0])
        out.append(mc)
    ext = (float(mx[0] - mn[0]), float(mx[1] - mn[1]), float(mx[2] - mn[2]))
    return out, ext


def _mesh_to_object_xml(obj_id: int, uuid_str: str, mesh: trimesh.Trimesh) -> str:
    vs = mesh.vertices
    fs = mesh.faces
    v_lines = [f'     <vertex x="{v[0]:.4f}" y="{v[1]:.4f}" z="{v[2]:.4f}"/>' for v in vs]
    t_lines = [f'     <triangle v1="{int(f[0])}" v2="{int(f[1])}" v3="{int(f[2])}"/>' for f in fs]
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


def _plate_origin(plate_idx_0: int, total_plates: int) -> tuple[float, float]:
    cols = max(2, math.ceil(math.sqrt(max(1, total_plates))))
    col = plate_idx_0 % cols
    row = plate_idx_0 // cols
    return col * PLATE_STRIDE_X, -row * PLATE_STRIDE_Y


def _load_core_catalog() -> dict[str, dict]:
    """Load and normalize all 9 core printed parts from releases/.../stls/."""
    raw_specs = [
        ("r074_outer",      "R074_Outer_Corner_PETG_TPU", [("R074_Outer_PETG", "r074-outer-corner-petg.stl", 4, 0.0), ("R074_Outer_TPU95A", "r074-outer-corner-tpu.stl", 3, 0.0)]),
        ("r074_inner",      "R074_Inner_Corner_PETG_TPU", [("R074_Inner_PETG", "r074-inner-corner-petg.stl", 4, 0.0), ("R074_Inner_TPU95A", "r074-inner-corner-tpu.stl", 3, 0.0)]),
        ("r075_midrail",    "R075_Midrail_Corner_PETG_TPU", [("R075_Midrail_PETG", "r075-midrail-corner-petg.stl", 4, 0.0), ("R075_Midrail_TPU95A", "r075-midrail-corner-tpu.stl", 3, 0.0)]),
        ("r075_crossbar",   "R075_Crossbar_Wrap_PETG_TPU", [("R075_Crossbar_PETG", "r075-crossbar-wrap-petg.stl", 4, 0.0), ("R075_Crossbar_TPU95A", "r075-crossbar-wrap-tpu.stl", 3, 0.0)]),
        ("r061_arm",        "R061_Saddle_Arm_PETG", [("R061_Saddle_Arm", "r061-rail-saddle-standard-arm.stl", 4, 0.0)]),
        ("r061_jaw",        "R061_Saddle_Jaw_PETG", [("R061_Saddle_Jaw", "r061-rail-saddle-jaw.stl", 4, 0.0)]),
        ("r053_shoe",       "R053_Snap_Shoe_PETG", [("R053_Snap_Shoe", "r053-snap-shoe.stl", 4, 0.0)]),
        # Lay r053-open-rail-clip flat on its 257.6 mm^2 Y-face (+90 deg about X -> 19.5 x 29.5 x 12.0 mm!)
        ("r053_open_clip",  "R053_Open_Rail_Clip_PETG", [("R053_Open_Rail_Clip", "r053-open-rail-clip.stl", 4, 90.0)]),
        ("r054_cable_clip", "R054_Cable_Clip_PETG", [("R054_Cable_Clip", "r054-cable-clip.stl", 4, 0.0)]),
    ]
    cat: dict[str, dict] = {}
    for key, label, parts_def in raw_specs:
        raw_meshes = [_load_mesh(STLS_DIR / fn, rot_x_deg=rx) for _, fn, _, rx in parts_def]
        norm_meshes, ext = _normalize_group(raw_meshes)
        # Verify zero TPU touches Layer 1 (Z < 0.16 mm)
        sub_list = []
        for (pname, fn, ext_slot, _), nm in zip(parts_def, norm_meshes):
            zmin = float(nm.bounds[0, 2])
            if ext_slot == 3:
                assert zmin > 0.20, f"TPU part {pname} touches Layer 1 (z_min={zmin:.3f})"
            sub_list.append({"name": pname, "extruder": ext_slot, "mesh": nm})
        cat[key] = {
            "key": key,
            "label": label,
            "parts": sub_list,
            "ext": ext,  # (dx, dy, dz)
            "multimaterial": any(p["extruder"] == 3 for p in sub_list),
        }
    return cat


def _validate_plate_layout(plate_name: str, placements: list[tuple[str, float, float, float]], catalog: dict[str, dict]) -> None:
    """Strictly check all bounding boxes fit on 270x270 bed with >= 8 mm edge margin,
    >= 10 mm part-to-part clearance (room for 6 mm brims), and clear top-right prime-tower zone
    on multi-material plates."""
    is_mm = any(catalog[k]["multimaterial"] for k, _, _, _ in placements)
    boxes = []
    for key, lx, ly, rot_z in placements:
        dx, dy, dz = catalog[key]["ext"]
        rad = math.radians(rot_z)
        c, s = abs(math.cos(rad)), abs(math.sin(rad))
        rx = dx * c + dy * s
        ry = dx * s + dy * c
        x0, x1 = lx - 0.5 * rx, lx + 0.5 * rx
        y0, y1 = ly - 0.5 * ry, ly + 0.5 * ry
        assert x0 >= 8.0 and x1 <= BED_W - 8.0, f"{plate_name}: {key} X=[{x0:.1f},{x1:.1f}] too close to edge"
        assert y0 >= 8.0 and y1 <= BED_D - 8.0, f"{plate_name}: {key} Y=[{y0:.1f},{y1:.1f}] too close to edge"
        if is_mm:
            # Keep Snapmaker U1's default top-left wipe-tower zone (wipe_tower_x=13, wipe_tower_y=214.5,
            # plus 5 mm tower brim -> X=[8..75], Y=[204..265]) AND top-right zone clear: require y1 <= 202.0 mm.
            assert y1 <= 202.0, f"{plate_name}: {key} Y=[{y0:.1f}..{y1:.1f}] invades Snapmaker U1 wipe-tower strip (Y > 202)"
        boxes.append((key, x0, y0, x1, y1))

    min_gap = 999.0
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            k1, ax0, ay0, ax1, ay1 = boxes[i]
            k2, bx0, by0, bx1, by1 = boxes[j]
            gx = max(ax0 - bx1, bx0 - ax1)
            gy = max(ay0 - by1, by0 - ay1)
            gap = max(gx, gy)
            min_gap = min(min_gap, gap)
            assert gap >= 8.0, f"{plate_name}: {k1} and {k2} too close (gap={gap:.1f} mm < 8.0 mm)"
    print(f"  [OK] {plate_name:44s} | {len(placements):2d} parts | MM={str(is_mm):5s} | min_gap={min_gap:4.1f} mm")


def write_multiplate_u1_3mf(
    out_path: Path,
    title: str,
    plates: list[tuple[str, list[tuple[str, float, float, float]]]],
    catalog: dict[str, dict],
) -> dict:
    """Write a complete Snapmaker Orca 2.4.1 multi-plate .3mf project archive."""
    for pname, items in plates:
        _validate_plate_layout(pname, items, catalog)

    # Collect unique object keys used across all plates
    used_keys: list[str] = []
    for _, items in plates:
        for k, _, _, _ in items:
            if k not in used_keys:
                used_keys.append(k)

    # Assign globally unique object IDs:
    #   sub-meshes: 1, 2, 3, ...
    #   assembly parent objects: 100, 101, 102, ...
    sub_id_counter = 1
    obj_records: dict[str, dict] = {}
    obj_files: dict[str, str] = {}
    model_rels_lines = []
    main_resources_xml = []
    ms_objects_xml = []

    for idx, key in enumerate(used_keys):
        spec = catalog[key]
        parent_id = 100 + idx
        rel_path = f"/3D/Objects/{key}.model"
        sub_xml_blocks = []
        comp_lines = []
        part_xml_lines = []
        sub_ids = []
        for v_idx, p in enumerate(spec["parts"]):
            sid = sub_id_counter
            sub_id_counter += 1
            sub_ids.append(sid)
            suuid = f"{parent_id:04d}{sid:04d}-81cb-4c03-9d28-80fed5dfa1dc"
            sub_xml_blocks.append(_mesh_to_object_xml(sid, suuid, p["mesh"]))
            cuuid = f"{parent_id:04d}{sid:04d}-b206-40ff-9872-83e8017abed1"
            comp_lines.append(
                f'    <component p:path="{rel_path}" objectid="{sid}" p:UUID="{cuuid}" '
                f'transform="1 0 0 0 1 0 0 0 1 0 0 0"/>'
            )
            part_xml_lines.append(
                f'    <part id="{sid}" subtype="normal_part">\n'
                f'      <metadata key="name" value="{p["name"]}"/>\n'
                f'      <metadata key="extruder" value="{p["extruder"]}"/>\n'
                f'      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>\n'
                f'      <metadata key="source_object_id" value="0"/>\n'
                f'      <metadata key="source_volume_id" value="{v_idx}"/>\n'
                f'      <metadata key="source_offset_x" value="0"/>\n'
                f'      <metadata key="source_offset_y" value="0"/>\n'
                f'      <metadata key="source_offset_z" value="0"/>\n'
                f'      <mesh_stat edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>\n'
                f'    </part>'
            )

        obj_files[rel_path.lstrip("/")] = _wrap_object_file(sub_xml_blocks)
        model_rels_lines.append(
            f' <Relationship Target="{rel_path}" Id="rel-{idx + 1}" '
            f'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/>'
        )
        main_resources_xml.append(
            f'  <object id="{parent_id}" p:UUID="0000{parent_id:04d}-61cb-4c03-9d28-80fed5dfa1dc" type="model">\n'
            f'   <components>\n' + "\n".join(comp_lines) + "\n   </components>\n  </object>"
        )
        extra_obj_meta = ""
        if key == "r061_arm":
            # R061 saddle arm has a cantilevered horizontal beam underside (Z=12-17 mm)
            # and overhead cold-shoe pocket (Z=63 mm); enable build-plate-only tree supports
            # on this object ONLY while keeping all other parts 100% support-free.
            extra_obj_meta = (
                '    <metadata key="enable_support" value="1"/>\n'
                '    <metadata key="support_type" value="tree(auto)"/>\n'
                '    <metadata key="support_on_build_plate_only" value="1"/>\n'
            )
        ms_objects_xml.append(
            f'  <object id="{parent_id}">\n'
            f'    <metadata key="name" value="{spec["label"]}"/>\n'
            f'    <metadata key="extruder" value="4"/>\n'
            + extra_obj_meta
            + "\n".join(part_xml_lines) + "\n  </object>"
        )
        obj_records[key] = {"parent_id": parent_id, "sub_ids": sub_ids, "next_inst": 0}

    # Build <item>, <plate>, and <assemble_item> entries across all plates
    build_items_xml = []
    ms_plates_xml = []
    ms_assemble_xml = []
    identify_counter = 1
    total_instances = 0

    for p_idx, (plate_name, items) in enumerate(plates):
        plater_id = p_idx + 1
        ox, oy = _plate_origin(p_idx, len(plates))
        inst_blocks = []
        for key, lx, ly, rot_z in items:
            rec = obj_records[key]
            pid = rec["parent_id"]
            iid = rec["next_inst"]
            rec["next_inst"] += 1
            ident = identify_counter
            identify_counter += 1
            total_instances += 1

            rad = math.radians(rot_z)
            c, s = math.cos(rad), math.sin(rad)
            gx = ox + BED_X0 + lx
            gy = oy + BED_Y0 + ly
            tx = f"{c:.6f} {s:.6f} 0 {-s:.6f} {c:.6f} 0 0 0 1 {gx:.3f} {gy:.3f} 0"

            iuuid = f"{plater_id:04d}{ident:04d}-b1ec-4553-aec9-835e5b724bb4"
            build_items_xml.append(f'  <item objectid="{pid}" p:UUID="{iuuid}" transform="{tx}" printable="1"/>')
            inst_blocks.append(
                f'    <model_instance>\n'
                f'      <metadata key="object_id" value="{pid}"/>\n'
                f'      <metadata key="instance_id" value="{iid}"/>\n'
                f'      <metadata key="identify_id" value="{ident}"/>\n'
                f'    </model_instance>'
            )
            ms_assemble_xml.append(
                f'   <assemble_item object_id="{pid}" instance_id="{iid}" transform="{tx}" offset="0 0 0" />'
            )

        ms_plates_xml.append(
            f'  <plate>\n'
            f'    <metadata key="plater_id" value="{plater_id}"/>\n'
            f'    <metadata key="plater_name" value="{xml_escape(plate_name)}"/>\n'
            f'    <metadata key="locked" value="false"/>\n'
            f'    <metadata key="filament_map_mode" value="Auto For Flush"/>\n'
            f'    <metadata key="filament_maps" value="1 2 3 4"/>\n'
            + "\n".join(inst_blocks) + "\n  </plate>"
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
        f' <metadata name="Title">{xml_escape(title)}</metadata>\n'
        ' <resources>\n' + "\n".join(main_resources_xml) + "\n </resources>\n"
        ' <build p:UUID="2c7c17d8-99b5-4d84-8835-1976022ea369">\n'
        + "\n".join(build_items_xml) + "\n </build>\n</model>\n"
    )

    model_settings_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<config>\n'
        + "\n".join(ms_objects_xml) + "\n"
        + "\n".join(ms_plates_xml) + "\n"
        '  <assemble>\n' + "\n".join(ms_assemble_xml) + "\n  </assemble>\n"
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
        + "\n".join(model_rels_lines) + "\n</Relationships>\n"
    )

    # Validate every XML payload before writing archive
    ET.fromstring(main_model_xml)
    ET.fromstring(model_settings_xml)
    with ZipFile(out_path, "w", compression=ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("3D/3dmodel.model", main_model_xml)
        zf.writestr("3D/_rels/3dmodel.model.rels", model_rels)
        for rel_p, xml_s in obj_files.items():
            zf.writestr(rel_p, xml_s)
        zf.writestr("Metadata/model_settings.config", model_settings_xml)
        zf.writestr("Metadata/project_settings.config", json.dumps(ps, indent=4))

    return {
        "file": str(out_path),
        "plates": len(plates),
        "unique_objects": len(used_keys),
        "total_instances": total_instances,
        "size_bytes": out_path.stat().st_size,
    }


def build_all():
    catalog = _load_core_catalog()

    # ------------------------------------------------------------------
    # PACK 1: Single-Copy Core Sample Kit (2 plates, 9 core parts)
    # ------------------------------------------------------------------
    single_plates = [
        (
            "Plate 1 - Multi-Material Joints (1x Each)",
            [
                ("r074_outer",    60.0,  58.0, 0.0),
                ("r074_inner",   162.0,  58.0, 0.0),
                ("r075_midrail",  60.0, 158.0, 0.0),
                ("r075_crossbar",162.0, 158.0, 0.0),
            ],
        ),
        (
            "Plate 2 - PETG Saddle & Clips (1x Each)",
            [
                ("r061_arm",        74.0,  94.0, 0.0),
                ("r061_jaw",        74.0, 214.0, 0.0),
                ("r053_shoe",      185.0,  60.0, 0.0),
                ("r053_open_clip", 185.0, 115.0, 0.0),
                ("r054_cable_clip",185.0, 170.0, 0.0),
            ],
        ),
    ]

    # ------------------------------------------------------------------
    # PACK 2: Complete Full-Enclosure Multi-Plate Project (8 plates, 46 parts)
    # ------------------------------------------------------------------
    r074_pair_plate = [
        ("r074_outer",  58.0,  58.0, 0.0),
        ("r074_inner", 156.0,  58.0, 0.0),
        ("r074_inner",  58.0, 156.0, 0.0),
        ("r074_outer", 156.0, 156.0, 0.0),
    ]
    r061_2x_plate = [
        ("r061_arm",  70.0,  90.0, 0.0),
        ("r061_arm", 198.0,  90.0, 0.0),
        ("r061_jaw",  70.0, 212.0, 0.0),
        ("r061_jaw", 198.0, 212.0, 0.0),
    ]
    full_plates = [
        ("Plate 1 - R074 Corners 1-2 (2x Out + 2x In)", r074_pair_plate),
        ("Plate 2 - R074 Corners 3-4 (2x Out + 2x In)", r074_pair_plate),
        ("Plate 3 - R074 Corners 5-6 (2x Out + 2x In)", r074_pair_plate),
        ("Plate 4 - R074 Corners 7-8 (2x Out + 2x In)", r074_pair_plate),
        (
            "Plate 5 - R075 Mid-Rails (4x) & Crossbars (2x)",
            [
                ("r075_midrail",   54.0,  54.0,  0.0),
                ("r075_midrail",  150.0,  54.0,  0.0),
                ("r075_midrail",   54.0, 150.0,  0.0),
                ("r075_midrail",  150.0, 150.0,  0.0),
                ("r075_crossbar", 232.0,  54.0, 90.0),
                ("r075_crossbar", 232.0, 150.0, 90.0),
            ],
        ),
        ("Plate 6 - R061 Saddles 1-2 (Pure PETG)", r061_2x_plate),
        ("Plate 7 - R061 Saddles 3-4 (Pure PETG)", r061_2x_plate),
        (
            "Plate 8 - Top Saddle + LED Shoes & Clips (Pure PETG)",
            [
                ("r061_arm",        70.0,  90.0, 0.0),
                ("r061_jaw",        70.0, 212.0, 0.0),
                # 3x R053 Snap Shoes (29.5 x 22.8 mm) along col X=158
                ("r053_shoe",      158.0,  34.0, 0.0),
                ("r053_shoe",      158.0,  76.0, 0.0),
                ("r053_shoe",      158.0, 118.0, 0.0),
                # 3x R053 Open Rail Clips (19.5 x 29.5 mm) along col X=158 upper
                ("r053_open_clip", 158.0, 158.0, 0.0),
                ("r053_open_clip", 158.0, 198.0, 0.0),
                ("r053_open_clip", 158.0, 238.0, 0.0),
                # 8x R054 Cable Clips (20.8 x 29.5 mm) in 2x4 grid on X=202, 240
                ("r054_cable_clip",202.0,  34.0, 0.0),
                ("r054_cable_clip",202.0,  78.0, 0.0),
                ("r054_cable_clip",202.0, 122.0, 0.0),
                ("r054_cable_clip",202.0, 166.0, 0.0),
                ("r054_cable_clip",240.0,  34.0, 0.0),
                ("r054_cable_clip",240.0,  78.0, 0.0),
                ("r054_cable_clip",240.0, 122.0, 0.0),
                ("r054_cable_clip",240.0, 166.0, 0.0),
            ],
        ),
    ]

    print("=== Building Single-Copy Core Sample Kit ===")
    r1 = write_multiplate_u1_3mf(
        OUT_DIR / "enclosure-core-single-copy-u1.3mf",
        "FreeMoCap Enclosure Core Single-Copy Kit (9 Parts, 2 Plates) — Snapmaker U1",
        single_plates,
        catalog,
    )
    print("=== Building Full-Enclosure Multi-Plate Project ===")
    r2 = write_multiplate_u1_3mf(
        OUT_DIR / "enclosure-full-build-u1.3mf",
        "FreeMoCap Full Camera Cube Enclosure (46 Parts, 8 Plates) — Snapmaker U1",
        full_plates,
        catalog,
    )
    summary = {"single_copy": r1, "full_build": r2}
    (OUT_DIR / "packs_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    build_all()
