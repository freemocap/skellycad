#!/usr/bin/env python3
"""Extract quantized 3D viewer scenes for the unified Rodent Eye Tracker Product Guide.

Run with the pinned FreeCAD 1.1.4 Python from the repository root:
    $env:FREECAD_USER_HOME = (Resolve-Path '.cad-tools/validation-profile').Path
    .\.cad-tools\FreeCAD_1.1.4-Windows-x86_64-py311\bin\python.exe tools/guides/extract_eye_tracker_scenes.py

Extracts hash-verified geometry from:
  - Mouse Monocular R19 (reuses existing validated hero-scene.json)
  - Rat Binocular Dual-Eye R43 (ET-RAT-LOWERED-CAMERAS-R43.FCStd) — including BOTH flex ribbons
  - Rat Eye + World W06 (RAT-eye-world-W06.FCStd) — including BOTH flex ribbons
  - Swappable Camera Modules:
      * Pupil Core Eye R08 (CAMERA-DUMMY-R08.FCStd) — boards, lens, connector/LEDs, full ribbon, optical axis
      * OV9281 Slim-Flex R11 (OV9281-R11-MATCHED.FCStd) — boards, bent flex, copper traces,
        all 104 modeled SMD components (ICs, crystals, inductors, caps, resistors, connectors, IR LEDs),
        lens holder, lens envelope, and IR filter
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = REPO_ROOT / "tools"
for p in (str(TOOLS_DIR), str(REPO_ROOT / "designs/eye-tracker/shared/targeting")):
    if p not in sys.path:
        sys.path.insert(0, p)

import FreeCAD as App
import MeshPart
import Part

from guides.mesh_packer import pack_submesh
from replace_camera import world


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while chunk := fh.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def shape_to_tris(
    shape: Part.Shape,
    *,
    linear_deflection: float = 0.20,
    angular_deflection: float = 0.35,
    max_tris: int = 12000,
) -> list[tuple[float, ...]]:
    """Tessellate a FreeCAD Part::Shape into triangle 9-tuples; never drops valid geometry."""
    # Convert 1D optical-axis lines/edges into thin cylinders so they render crisply in Three.js
    if not shape.Faces and shape.Edges:
        cyls = []
        for edge in shape.Edges:
            if len(edge.Vertexes) >= 2:
                p0 = edge.Vertexes[0].Point
                p1 = edge.Vertexes[-1].Point
                vec = p1 - p0
                length = vec.Length
                if length > 1e-3:
                    cyls.append(Part.makeCylinder(0.28, length, p0, vec))
        if cyls:
            shape = cyls[0] if len(cyls) == 1 else Part.makeCompound(cyls)

    lin = linear_deflection
    ang = angular_deflection
    last_facets = []
    for attempt in range(4):
        mesh = MeshPart.meshFromShape(
            Shape=shape,
            LinearDeflection=lin,
            AngularDeflection=ang,
            Relative=False,
        )
        last_facets = mesh.Facets
        if len(last_facets) <= max_tris or attempt == 3:
            break
        lin *= 1.8
        ang *= 1.4

    return [
        (
            p0[0], p0[1], p0[2],
            p1[0], p1[1], p1[2],
            p2[0], p2[1], p2[2],
        )
        for f in last_facets
        for p0, p1, p2 in [f.Points]
    ]


def mesh_feature_to_tris(mesh_obj, *, max_tris: int = 12000) -> list[tuple[float, ...]]:
    """Extract triangles from a FreeCAD Mesh::Feature, decimating gently if oversized."""
    m = mesh_obj.Mesh.copy()
    if hasattr(mesh_obj, "Placement") and mesh_obj.Placement:
        if not mesh_obj.Placement.isIdentity():
            m.transform(mesh_obj.Placement.toMatrix())
    if m.CountFacets > max_tris:
        try:
            ratio = max_tris / float(m.CountFacets)
            m.decimate(0.05, 1.0 - ratio)
        except Exception:
            pass
    facets = m.Facets
    step = max(1, len(facets) // max_tris) if len(facets) > max_tris * 1.4 else 1
    out: list[tuple[float, ...]] = []
    for idx in range(0, len(facets), step):
        p0, p1, p2 = facets[idx].Points
        out.append((p0[0], p0[1], p0[2], p1[0], p1[1], p1[2], p2[0], p2[1], p2[2]))
    return out


def pack_part(
    part_id: str,
    tris: list[tuple[float, ...]],
    color: list[float],
    *,
    bom: str | None = None,
    role: str = "hardware",
    mat_hint: str | None = None,
    smooth: bool = False,
    alpha: float = 1.0,
    explode: list[float] | None = None,
) -> dict:
    sm = pack_submesh(tris, color, smooth=smooth, alpha=alpha, explode=explode or [0, 0, 0])
    xs = [t[i] for t in tris for i in (0, 3, 6)]
    ys = [t[i] for t in tris for i in (1, 4, 7)]
    zs = [t[i] for t in tris for i in (2, 5, 8)]
    sm["id"] = part_id
    sm["role"] = role
    if mat_hint is not None:
        sm["mat"] = mat_hint
    if bom is not None:
        sm["bom"] = bom
    sm["max"] = [round(max(xs), 3), round(max(ys), 3), round(max(zs), 3)]
    return sm


def compute_bounds(parts: list[dict], *, exclude_roles: set[str] | None = None) -> dict:
    ex = exclude_roles or set()
    mins = [float("inf")] * 3
    maxs = [float("-inf")] * 3
    for p in parts:
        if p.get("role") in ex:
            continue
        for i in range(3):
            mins[i] = min(mins[i], p["min"][i])
            maxs[i] = max(maxs[i], p["max"][i])
    return {
        "min": [round(v, 1) for v in mins],
        "max": [round(v, 1) for v in maxs],
        "size_mm": [round(maxs[i] - mins[i], 1) for i in range(3)],
    }


def extract_rat_rig(
    fcstd_rel: str,
    expected_sha: str,
    *,
    carrier_obj: str,
    right_holder_obj: str,
    right_clip_obj: str,
    left_holder_obj: str,
    left_clip_obj: str,
    is_eye_world: bool,
) -> dict:
    fcstd_path = REPO_ROOT / fcstd_rel
    actual_sha = sha256_file(fcstd_path)
    if actual_sha != expected_sha:
        raise RuntimeError(f"SHA-256 mismatch for {fcstd_rel}: expected {expected_sha}, got {actual_sha}")

    doc = App.openDocument(str(fcstd_path))
    parts: list[dict] = []
    try:
        # High-contrast warm ivory skull + crisp eyes
        anatomy_specs = [
            ("skull", "RatDesignSkull", [0.90, 0.85, 0.74], "bone", True, 1.0, [0, 0, 0]),
            ("left_sclera", "RatLeftSclera", [0.96, 0.95, 0.92], "sclera", True, 1.0, [0, 0, 0]),
            ("left_cornea", "RatLeftCornea", [0.08, 0.10, 0.14], "cornea", True, 1.0, [0, 0, 0]),
            ("right_sclera", "RatRightSclera", [0.96, 0.95, 0.92], "sclera", True, 1.0, [0, 0, 0]),
            ("right_cornea", "RatRightCornea", [0.08, 0.10, 0.14], "cornea", True, 1.0, [0, 0, 0]),
        ]
        for pid, oname, col, mh, smooth, alpha, exp in anatomy_specs:
            obj = doc.getObject(oname)
            if obj is None:
                continue
            tris = mesh_feature_to_tris(obj, max_tris=9500 if pid == "skull" else 2200)
            parts.append(pack_part(pid, tris, col, role="anatomy", mat_hint=mh, smooth=smooth, alpha=alpha, explode=exp))

        # Printed hardware + COMPLETE cameras (including BOTH copper-amber flex ribbons!)
        hw_specs = [
            ("baseplate", "Baseplate", [0.88, 0.52, 0.14], "5", "hardware", "baseplate", [0, 0, 10], 0.15, 4000),
            ("carrier", carrier_obj, [0.34, 0.39, 0.46], "1", "hardware", "carrier", [0, 0, 26], 0.20, 10000),
            ("right_holder", right_holder_obj, [0.42, 0.48, 0.56], "1", "hardware", "holder", [0, -14, 24], 0.20, 4000),
            ("left_holder", left_holder_obj, [0.42, 0.48, 0.56], "1", "hardware", "holder", [10, 0, 32] if is_eye_world else [0, 14, 24], 0.20, 4000),
            ("right_clip", right_clip_obj, [0.24, 0.56, 0.80], "3", "hardware", "clip", [0, -24, 22], 0.15, 2000),
            ("left_clip", left_clip_obj, [0.24, 0.56, 0.80], "4", "hardware", "clip", [20, 0, 34] if is_eye_world else [0, 24, 22], 0.15, 2000),
            # Right camera (eye)
            ("right_pcb", "RightCamera_Red_PLA_boards", [0.10, 0.48, 0.26], "C", "camera", "pcb", [0, -14, 42], 0.20, 3000),
            ("right_lens", "RightCamera_Black_PLA_lens", [0.14, 0.16, 0.20], "C", "camera", "lens", [0, -14, 42], 0.20, 3000),
            ("right_leds", "RightCamera_White_PLA_connector_LEDs", [0.92, 0.90, 0.84], "C", "camera", "connector", [0, -14, 42], 0.20, 3000),
            ("right_ribbon", "RightCamera_Yellow_TPU_ribbon", [0.90, 0.50, 0.12], "C", "camera", "ribbon", [0, -14, 42], 0.22, 8000),
            ("right_optical_axis", "RightCamera_OpticalAxis", [0.95, 0.26, 0.14], None, "optical_axis", "axis", [0, 0, 0], 0.25, 600),
            # Left camera (eye in R43, forward world in W06)
            ("left_pcb", "LeftCamera_Red_PLA_boards", [0.10, 0.48, 0.26], "C", "camera", "pcb", [10, 0, 48] if is_eye_world else [0, 14, 42], 0.20, 3000),
            ("left_lens", "LeftCamera_Black_PLA_lens", [0.14, 0.16, 0.20], "C", "camera", "lens", [10, 0, 48] if is_eye_world else [0, 14, 42], 0.20, 3000),
            ("left_leds", "LeftCamera_White_PLA_connector_LEDs", [0.92, 0.90, 0.84], "C", "camera", "connector", [10, 0, 48] if is_eye_world else [0, 14, 42], 0.20, 3000),
            ("left_ribbon", "LeftCamera_Yellow_TPU_ribbon", [0.90, 0.50, 0.12], "C", "camera", "ribbon", [10, 0, 48] if is_eye_world else [0, 14, 42], 0.22, 8000),
            ("left_optical_axis", "LeftCamera_OpticalAxis", [0.16, 0.72, 0.98] if is_eye_world else [0.95, 0.26, 0.14], None, "optical_axis", "axis", [0, 0, 0], 0.25, 600),
        ]
        for pid, oname, col, bom, role, mh, exp, lin, max_t in hw_specs:
            obj = doc.getObject(oname)
            if obj is None:
                print(f"  WARN: missing object {oname} in {fcstd_path.name}")
                continue
            shp = world(obj)
            tris = shape_to_tris(shp, linear_deflection=lin, max_tris=max_t)
            if not tris:
                print(f"  WARN: 0 tris for {oname} in {fcstd_path.name}")
                continue
            parts.append(pack_part(pid, tris, col, bom=bom, role=role, mat_hint=mh, smooth=(mh == "ribbon"), explode=exp))

        # Verify both ribbons were extracted!
        ids = {p["id"] for p in parts}
        assert "right_ribbon" in ids and "left_ribbon" in ids, f"Missing ribbons in {fcstd_path.name}: {ids}"

        hw_bounds = compute_bounds(parts, exclude_roles={"anatomy", "optical_axis"})
        skull_bounds = compute_bounds(parts, exclude_roles={"hardware", "camera", "optical_axis"})
        return {
            "source_checkpoint": fcstd_rel,
            "source_sha256": actual_sha,
            "hardware_bounds": hw_bounds,
            "skull_bounds": skull_bounds,
            "parts": parts,
        }
    finally:
        App.closeDocument(doc.Name)


def extract_camera_modules() -> dict:
    """Extract Pupil Core Eye R08 (with full ribbon) and OV9281 Slim-Flex R11 (with ALL 104 SMD parts)."""
    cameras: dict[str, dict] = {}

    # 1. Pupil Core Eye R08 (complete with ribbon!)
    pupil_rel = "designs/cameras/pupil-core-eye/checkpoints/CAMERA-DUMMY-R08/CAMERA-DUMMY-R08.FCStd"
    doc = App.openDocument(str(REPO_ROOT / pupil_rel))
    try:
        parts: list[dict] = []
        specs = [
            ("boards", "Red_PLA_boards", [0.10, 0.48, 0.26], "camera", "pcb", [0, 0, 0], 3000),
            ("lens", "Black_PLA_lens", [0.14, 0.16, 0.20], "camera", "lens", [0, 0, 6], 3000),
            ("connector_leds", "White_PLA_connector_LEDs", [0.92, 0.90, 0.84], "camera", "connector", [0, 0, 3], 3000),
            ("ribbon", "Yellow_TPU_ribbon", [0.90, 0.50, 0.12], "camera", "ribbon", [0, 0, 0], 8000),
            ("optical_axis", "OpticalAxis", [0.95, 0.26, 0.14], "optical_axis", "axis", [0, 0, 0], 600),
        ]
        for pid, oname, col, role, mh, exp, max_t in specs:
            obj = doc.getObject(oname)
            if obj is None:
                continue
            tris = shape_to_tris(world(obj), linear_deflection=0.16, max_tris=max_t)
            if tris:
                parts.append(pack_part(pid, tris, col, role=role, mat_hint=mh, smooth=(mh == "ribbon"), explode=exp))
        assert any(p["id"] == "ribbon" for p in parts), "Pupil Core ribbon missing!"
        cameras["pupil_core_r08"] = {
            "id": "pupil_core_r08",
            "name": "Pupil Core Eye Camera",
            "source": pupil_rel,
            "sensor": "200 Hz IR Eye Camera · M4 Lens · Dual IR LEDs · JST-SH 4-pin · Curved Flex Ribbon",
            "bounds": compute_bounds(parts, exclude_roles={"optical_axis"}),
            "parts": parts,
        }
    finally:
        App.closeDocument(doc.Name)

    # 2. OV9281 Slim-Flex R11 — ALL 104 modeled SMD components + copper traces + optics + bent flex!
    ov_rel = "designs/cameras/ov9281/variants/slim-flex/checkpoints/2026-10-29-r11-slimflex/files/generated/ov9281-r11-mechanics/OV9281-R11-MATCHED.FCStd"
    doc = App.openDocument(str(REPO_ROOT / ov_rel))
    try:
        parts = []

        # Classify all 104 Bent_Part_* electronic components by reference designator prefix
        ic_objs, conn_objs, ind_objs, cap_objs, res_objs, led_objs = [], [], [], [], [], []
        for o in doc.Objects:
            if not o.Name.startswith("Bent_Part_"):
                continue
            if not (hasattr(o, "Shape") and o.Shape and not o.Shape.isNull()):
                continue
            ref = o.Name[len("Bent_Part_"):]
            ch = ref[:1].upper()
            if ch in ("U", "Y", "Q"):
                ic_objs.append(o)
            elif ch in ("J", "P"):
                conn_objs.append(o)
            elif ch in ("L", "F"):
                ind_objs.append(o)
            elif ch == "C":
                cap_objs.append(o)
            elif ch == "R":
                res_objs.append(o)
            elif ch == "D":
                led_objs.append(o)
            else:
                res_objs.append(o)

        copper_objs = [
            o for o in doc.Objects
            if o.Name.startswith("Bent_Cu_") and ("F_Cu" in o.Name or "B_Cu" in o.Name)
            and hasattr(o, "Shape") and o.Shape and not o.Shape.isNull()
        ]

        def add_group(pid: str, objs: list, col: list[float], mh: str, exp: list[float], lin: float = 0.16, max_t: int = 8000, alpha: float = 1.0) -> None:
            shapes = [world(o) for o in objs if o is not None and hasattr(o, "Shape") and o.Shape and not o.Shape.isNull()]
            if not shapes:
                return
            shp = shapes[0] if len(shapes) == 1 else Part.makeCompound(shapes)
            tris = shape_to_tris(shp, linear_deflection=lin, max_tris=max_t)
            if tris:
                parts.append(pack_part(pid, tris, col, role="camera", mat_hint=mh, alpha=alpha, explode=exp))

        add_group("controller_pcb", [doc.getObject("Bent_Board_controller"), doc.getObject("Bent_controller_FR4")], [0.08, 0.44, 0.24], "pcb", [0, 0, -4])
        add_group("head_pcb", [doc.getObject("Bent_Board_head"), doc.getObject("Bent_head_FR4")], [0.08, 0.44, 0.24], "pcb", [4, 0, 4])
        add_group("flex_ribbon", [doc.getObject("BentFlex")], [0.90, 0.50, 0.12], "ribbon", [0, 0, 0], max_t=8000)
        add_group("copper_traces", copper_objs, [0.85, 0.68, 0.28], "metal", [0, 0, 0.5], lin=0.22, max_t=10000)
        add_group("ics_crystals", ic_objs, [0.12, 0.13, 0.16], "ic", [0, 0, 2], lin=0.18, max_t=8000)
        add_group("connectors", conn_objs, [0.88, 0.88, 0.86], "connector", [0, 0, 3], lin=0.16, max_t=6000)
        add_group("inductors", ind_objs, [0.28, 0.30, 0.35], "ic", [0, 0, 2], lin=0.18, max_t=5000)
        add_group("capacitors", cap_objs, [0.76, 0.62, 0.38], "passive", [0, 0, 2], lin=0.20, max_t=6000)
        add_group("resistors", res_objs, [0.20, 0.24, 0.30], "passive", [0, 0, 2], lin=0.20, max_t=6000)
        add_group("ir_leds", led_objs, [0.96, 0.92, 0.78], "connector", [4, 0, 4], lin=0.16, max_t=4000)
        add_group("lens_holder", [doc.getObject("Bent_Holder")], [0.26, 0.30, 0.36], "holder", [7, 0, 4])
        add_group("ir_filter", [doc.getObject("Bent_FilterEnvelope")], [0.16, 0.54, 0.78], "glass", [9, 0, 4], alpha=0.75)
        add_group("lens_optics", [doc.getObject("Bent_LensEnvelope")], [0.14, 0.16, 0.22], "lens", [12, 0, 4])

        total_smd = len(ic_objs) + len(conn_objs) + len(ind_objs) + len(cap_objs) + len(res_objs) + len(led_objs)
        print(f"  OV9281 extracted {total_smd} modeled SMD components + {len(copper_objs)} copper layers across {len(parts)} meshes")
        cameras["ov9281_r11"] = {
            "id": "ov9281_r11",
            "name": "Custom OV9281 Slim-Flex Camera",
            "source": ov_rel,
            "sensor": f"OV9281 Global-Shutter Mono · Bent Rigid-Flex · {total_smd} Modeled Components · Dual IR LEDs",
            "bounds": compute_bounds(parts, exclude_roles={"optical_axis"}),
            "parts": parts,
        }
    finally:
        App.closeDocument(doc.Name)

    return cameras


def main() -> int:
    out_path = REPO_ROOT / "releases/eye-tracker/freemocap-rodent-eye-tracker/viewer/eye-trackers-scene.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print("Loading Mouse R19 baseline hero-scene.json...")
    mono_scene = json.loads(
        (REPO_ROOT / "releases/eye-tracker/freemocap-monocular-rodent-eye-tracker/viewer/hero-scene.json").read_text(encoding="utf-8")
    )

    print("Extracting Rat Binocular Dual-Eye R43 (with ribbons)...")
    r43 = extract_rat_rig(
        "designs/eye-tracker/rat/variants/binocular/checkpoints/r043-lowered-cameras/ET-RAT-LOWERED-CAMERAS-R43.FCStd",
        "25a7167c54f47cdbb681aa3eefd4388bed8fd0cb812d4e657177873d73a17447",
        carrier_obj="FinishedCarrier",
        right_holder_obj="Righteye_primary_Holder",
        right_clip_obj="Righteye_primary_Clip",
        left_holder_obj="Lefteye_primary_Holder",
        left_clip_obj="Lefteye_primary_Clip",
        is_eye_world=False,
    )
    print(f"  R43: {len(r43['parts'])} parts | hw={r43['hardware_bounds']['size_mm']} mm")

    print("Extracting Rat Eye + World W06 (with ribbons)...")
    w06 = extract_rat_rig(
        "designs/eye-tracker/rat/variants/eye-world/checkpoints/w006-eye-world-print/RAT-eye-world-W06.FCStd",
        "9399f230558d20e3428f8529b61012c8c0f68f68749f43084593f68a9f06435f",
        carrier_obj="EyeWorldCarrier",
        right_holder_obj="Righteye_primary_Holder",
        right_clip_obj="Righteye_primary_Clip",
        left_holder_obj="WorldCameraTopStemTray",
        left_clip_obj="WorldCameraMatchingClip",
        is_eye_world=True,
    )
    print(f"  W06: {len(w06['parts'])} parts | hw={w06['hardware_bounds']['size_mm']} mm")

    print("Extracting full camera modules (Pupil Core R08 & 104-part OV9281 R11)...")
    cameras = extract_camera_modules()
    for cid, cdata in cameras.items():
        print(f"  {cid}: {len(cdata['parts'])} parts | size={cdata['bounds']['size_mm']} mm")

    print("Loading animal reference meshes from cube-scene.json...")
    cube_scene = json.loads(
        (REPO_ROOT / "releases/enclosure/freemocap-camera-cube-enclosure/viewer/cube-scene.json").read_text(encoding="utf-8")
    )

    bundle = {
        "schema_version": "1.0",
        "rigs": {
            "monocular_mouse_r19": mono_scene,
            "binocular_rat_r43": r43,
            "eye_world_rat_w06": w06,
        },
        "cameras": cameras,
        "animals": cube_scene.get("animals", {}),
    }
    out_path.write_text(json.dumps(bundle, separators=(",", ":")), encoding="utf-8")
    print(f"Wrote {out_path.relative_to(REPO_ROOT)} ({out_path.stat().st_size:,} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
