"""Update releases/enclosure/freemocap-camera-cube-enclosure/viewer/cube-scene.json
so the interactive 3D hero workbench, orthographic multiview, and 3D exploded view
render the ACTUAL multi-material PETG (#2D9E59) + 95A TPU (#F4C032) hardware:
  - 8x R074 Inner 3-Way Corners (PETG + 95A TPU)   [BOM 2]
  - 8x R074 Outer 3-Way Corners (PETG + 95A TPU)   [BOM 2b]
  - 4x R075 Sliding Mid-Rail Corners (PETG + TPU)  [BOM 3]
  - 2x R075 Crossbar Double-T Wraps (PETG + TPU)   [BOM 4]

Run with FreeCAD's Python runtime:
    .cad-tools/FreeCAD_1.1.4-Windows-x86_64-py311/bin/python.exe designs/enclosure/shared/update_guide_cube_scene.py
"""
from __future__ import annotations

import base64
import importlib.util
import json
import math
import struct
import sys
import zlib
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part

ROOT = Path(__file__).resolve().parents[3]
SCENE_PATH = ROOT / "releases/enclosure/freemocap-camera-cube-enclosure/viewer/cube-scene.json"

PETG_COL = [0.176, 0.620, 0.349]   # Green PETG (#2D9E59)
TPU_COL  = [0.957, 0.753, 0.196]   # Yellow 95A TPU (#F4C032)

V = App.Vector


def _load_module(mod_name: str, file_path: Path):
    spec = importlib.util.spec_from_file_location(mod_name, str(file_path))
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def _shape_to_tris(shape: Part.Shape, lin_defl: float = 0.22, ang_defl: float = 0.34) -> list[tuple[float, ...]]:
    m = MeshPart.meshFromShape(
        Shape=shape,
        LinearDeflection=lin_defl,
        AngularDeflection=ang_defl,
        Relative=False,
    )
    pts, facets = m.Topology
    tris: list[tuple[float, ...]] = []
    for i0, i1, i2 in facets:
        p0, p1, p2 = pts[i0], pts[i1], pts[i2]
        tris.append((p0.x, p0.y, p0.z, p1.x, p1.y, p1.z, p2.x, p2.y, p2.z))
    return tris


def _xform_tris(
    tris: list[tuple[float, ...]],
    e1: tuple[float, float, float],
    e2: tuple[float, float, float],
    e3: tuple[float, float, float],
    origin: tuple[float, float, float],
) -> list[tuple[float, ...]]:
    """Apply proper rigid transform (det = +1) p_world = origin + x*e1 + y*e2 + z*e3."""
    ox, oy, oz = origin
    a1, a2, a3 = e1
    b1, b2, b3 = e2
    c1, c2, c3 = e3
    # Verify det == +1 so triangle winding is strictly preserved
    det = (
        a1 * (b2 * c3 - b3 * c2)
        - b1 * (a2 * c3 - a3 * c2)
        + c1 * (a2 * b3 - a3 * b2)
    )
    assert abs(det - 1.0) < 1e-6, f"Non-proper transform det={det}"
    out: list[tuple[float, ...]] = []
    for t in tris:
        x0, y0, z0, x1, y1, z1, x2, y2, z2 = t
        out.append((
            ox + x0 * a1 + y0 * b1 + z0 * c1,
            oy + x0 * a2 + y0 * b2 + z0 * c2,
            oz + x0 * a3 + y0 * b3 + z0 * c3,
            ox + x1 * a1 + y1 * b1 + z1 * c1,
            oy + x1 * a2 + y1 * b2 + z1 * c2,
            oz + x1 * a3 + y1 * b3 + z1 * c3,
            ox + x2 * a1 + y2 * b1 + z2 * c1,
            oy + x2 * a2 + y2 * b2 + z2 * c2,
            oz + x2 * a3 + y2 * b3 + z2 * c3,
        ))
    return out


def _pack_scene_part(
    part_id: str,
    tris: list[tuple[float, ...]],
    color: list[float],
    explode: list[float],
    param: dict,
    *,
    scenes: list[str] | None = None,
    smooth: bool = False,
) -> dict:
    xs = [t[i] for t in tris for i in (0, 3, 6)]
    ys = [t[i] for t in tris for i in (1, 4, 7)]
    zs = [t[i] for t in tris for i in (2, 5, 8)]
    bmin = (min(xs), min(ys), min(zs))
    bmax = (max(xs), max(ys), max(zs))
    span = max(bmax[0] - bmin[0], bmax[1] - bmin[1], bmax[2] - bmin[2], 1e-4)
    scale = 32760.0 / span

    raw = bytearray(len(tris) * 18)
    off = 0
    for t in tris:
        struct.pack_into(
            "<9h",
            raw,
            off,
            int(round((t[0] - bmin[0]) * scale)),
            int(round((t[1] - bmin[1]) * scale)),
            int(round((t[2] - bmin[2]) * scale)),
            int(round((t[3] - bmin[0]) * scale)),
            int(round((t[4] - bmin[1]) * scale)),
            int(round((t[5] - bmin[2]) * scale)),
            int(round((t[6] - bmin[0]) * scale)),
            int(round((t[7] - bmin[1]) * scale)),
            int(round((t[8] - bmin[2]) * scale)),
        )
        off += 18
    comp = zlib.compress(bytes(raw), level=9)
    return {
        "id": part_id,
        "scenes": scenes if scenes is not None else ["assembly", "optics"],
        "n": len(tris),
        "min": [round(bmin[0], 3), round(bmin[1], 3), round(bmin[2], 3)],
        "max": [round(bmax[0], 3), round(bmax[1], 3), round(bmax[2], 3)],
        "invScale": round(1.0 / scale, 8),
        "color": color,
        "alpha": 1.0,
        "smooth": smooth,
        "explode": explode,
        "param": param,
        "b64": base64.b64encode(comp).decode("ascii"),
    }


def main() -> None:
    print("Loading R074 and R075 CAD builders...")
    r074 = _load_module(
        "r074_build_mod",
        ROOT / "designs/enclosure/corner-joints/studies/r074-tnut-cradle-corners/build.py",
    )
    r075 = _load_module(
        "r075_build_mod",
        ROOT / "designs/enclosure/corner-joints/studies/r075-multimaterial-midrail-crossbar/build.py",
    )

    print("Building R074 Inner & Outer solid models...")
    out_petg, out_tpu, _ = r074.make_outer_corner()
    in_petg, in_tpu, _ = r074.make_inner_corner()
    print("Building R075 Mid-Rail & Crossbar solid models...")
    mid_petg, mid_tpu, _ = r075.make_midrail_corner()
    cb_petg, cb_tpu, _ = r075.make_crossbar_wrap()

    # Tessellate at crisp web-viewer resolution (smooth fillets, compact file size)
    print("Tessellating web-viewer meshes...")
    t_in_petg  = _shape_to_tris(in_petg,  lin_defl=0.22, ang_defl=0.36)
    t_in_tpu   = _shape_to_tris(in_tpu,   lin_defl=0.24, ang_defl=0.38)
    t_out_petg = _shape_to_tris(out_petg, lin_defl=0.22, ang_defl=0.36)
    t_out_tpu  = _shape_to_tris(out_tpu,  lin_defl=0.24, ang_defl=0.38)
    t_mid_petg = _shape_to_tris(mid_petg, lin_defl=0.22, ang_defl=0.36)
    t_mid_tpu  = _shape_to_tris(mid_tpu,  lin_defl=0.24, ang_defl=0.38)
    t_cb_petg  = _shape_to_tris(cb_petg,  lin_defl=0.22, ang_defl=0.36)
    t_cb_tpu   = _shape_to_tris(cb_tpu,   lin_defl=0.24, ang_defl=0.38)
    print(
        f"  Tris: R074_In=({len(t_in_petg)}+{len(t_in_tpu)}), "
        f"R074_Out=({len(t_out_petg)}+{len(t_out_tpu)}), "
        f"R075_Mid=({len(t_mid_petg)}+{len(t_mid_tpu)}), "
        f"R075_CB=({len(t_cb_petg)}+{len(t_cb_tpu)})"
    )

    scene = json.loads(SCENE_PATH.read_text(encoding="utf-8"))
    old_parts = scene["parts"]

    # Remove ALL obsolete corner, cap, screw, R057 midrail, and R060 wrap parts
    stale_prefixes = ("corner_3way_", "corner_screws_", "corner_cap_", "r057_", "r060_", "r074_", "r075_")
    kept_before = []
    kept_after = []
    insert_done = False
    for p in old_parts:
        pid = p["id"]
        if pid.startswith(stale_prefixes):
            insert_done = True
            continue
        if not insert_done:
            kept_before.append(p)
        else:
            kept_after.append(p)

    new_joint_parts: list[dict] = []

    # 1. 8x R074 Inner + Outer Corners (proper det=+1 rotations onto all 8 cube vertices [0..540]^3)
    #    Each entry: (idx_1based, sx, sy, sz, origin, e1, e2, e3)
    corners_spec = [
        (1, 0, 0, 0, (  0.0,   0.0,   0.0), ( 1,  0,  0), ( 0,  1,  0), ( 0,  0,  1)),
        (2, 1, 0, 0, (540.0,   0.0,   0.0), ( 0,  1,  0), (-1,  0,  0), ( 0,  0,  1)),
        (3, 1, 1, 0, (540.0, 540.0,   0.0), (-1,  0,  0), ( 0, -1,  0), ( 0,  0,  1)),
        (4, 0, 1, 0, (  0.0, 540.0,   0.0), ( 0, -1,  0), ( 1,  0,  0), ( 0,  0,  1)),
        (5, 0, 0, 1, (  0.0,   0.0, 540.0), ( 0,  1,  0), ( 1,  0,  0), ( 0,  0, -1)),
        (6, 1, 0, 1, (540.0,   0.0, 540.0), (-1,  0,  0), ( 0,  1,  0), ( 0,  0, -1)),
        (7, 1, 1, 1, (540.0, 540.0, 540.0), ( 0, -1,  0), (-1,  0,  0), ( 0,  0, -1)),
        (8, 0, 1, 1, (  0.0, 540.0, 540.0), ( 1,  0,  0), ( 0, -1,  0), ( 0,  0, -1)),
    ]
    for idx, sx, sy, sz, orig, e1, e2, e3 in corners_spec:
        dx = -1.0 if sx == 0 else 1.0
        dy = -1.0 if sy == 0 else 1.0
        dz = -1.0 if sz == 0 else 1.0
        param = {"type": "rigid", "sx": sx, "sy": sy, "sz": sz, "zm": 0}
        # Inner corner explodes slightly inward-upward/downward near the rails; Outer explodes cleanly outward along diagonal
        exp_in  = [round(dx * 12.0, 1), round(dy * 12.0, 1), round(6.0 if sz == 0 else 22.0, 1)]
        exp_out = [round(dx * 78.0, 1), round(dy * 78.0, 1), round(0.0 if sz == 0 else 76.0, 1)]

        new_joint_parts.append(_pack_scene_part(
            f"r074_inner_petg_{idx}", _xform_tris(t_in_petg, e1, e2, e3, orig), PETG_COL, exp_in, param
        ))
        new_joint_parts.append(_pack_scene_part(
            f"r074_inner_tpu_{idx}",  _xform_tris(t_in_tpu,  e1, e2, e3, orig), TPU_COL,  exp_in, param
        ))
        new_joint_parts.append(_pack_scene_part(
            f"r074_outer_petg_{idx}", _xform_tris(t_out_petg, e1, e2, e3, orig), PETG_COL, exp_out, param
        ))
        new_joint_parts.append(_pack_scene_part(
            f"r074_outer_tpu_{idx}",  _xform_tris(t_out_tpu,  e1, e2, e3, orig), TPU_COL,  exp_out, param
        ))

    # 2. 4x R075 Sliding Mid-Rail Corners at Z = 270.0 on the 4 vertical posts
    midrails_spec = [
        (1, 0, 0, ( 10.0,  10.0, 270.0), ( 1,  0, 0), ( 0,  1, 0), (0, 0, 1), [-68.0, -68.0, 0.0]),
        (2, 1, 0, (530.0,  10.0, 270.0), ( 0,  1, 0), (-1,  0, 0), (0, 0, 1), [ 68.0, -68.0, 0.0]),
        (3, 1, 1, (530.0, 530.0, 270.0), (-1,  0, 0), ( 0, -1, 0), (0, 0, 1), [ 68.0,  68.0, 0.0]),
        (4, 0, 1, ( 10.0, 530.0, 270.0), ( 0, -1, 0), ( 1,  0, 0), (0, 0, 1), [-68.0,  68.0, 0.0]),
    ]
    for idx, sx, sy, orig, e1, e2, e3, exp in midrails_spec:
        param = {"type": "rigid", "sx": sx, "sy": sy, "sz": 0.0, "zm": 1}
        new_joint_parts.append(_pack_scene_part(
            f"r075_midrail_petg_{idx}", _xform_tris(t_mid_petg, e1, e2, e3, orig), PETG_COL, exp, param
        ))
        new_joint_parts.append(_pack_scene_part(
            f"r075_midrail_tpu_{idx}",  _xform_tris(t_mid_tpu,  e1, e2, e3, orig), TPU_COL,  exp, param
        ))

    # 3. 2x R075 Crossbar Double-T Wraps at X = 167.0, Z_top = 540.0 on front (Y=10) & back (Y=530) top rails
    crossbars_spec = [
        (1, 0.0, (167.0,  10.0, 540.0), ( 1,  0, 0), ( 0,  1, 0), (0, 0, 1), [0.0, -54.0, 76.0]),
        (2, 1.0, (167.0, 530.0, 540.0), (-1,  0, 0), ( 0, -1, 0), (0, 0, 1), [0.0,  54.0, 76.0]),
    ]
    for idx, sy, orig, e1, e2, e3, exp in crossbars_spec:
        param = {"type": "rigid", "sx": 0.5, "sy": sy, "sz": 1.0, "zm": 0}
        new_joint_parts.append(_pack_scene_part(
            f"r075_crossbar_petg_{idx}", _xform_tris(t_cb_petg, e1, e2, e3, orig), PETG_COL, exp, param
        ))
        new_joint_parts.append(_pack_scene_part(
            f"r075_crossbar_tpu_{idx}",  _xform_tris(t_cb_tpu,  e1, e2, e3, orig), TPU_COL,  exp, param
        ))

    # Verify exact bounding boxes of the new joints sit flush on the 540 mm frame
    print("\nBounding-box spot checks:")
    for p in new_joint_parts:
        if p["id"].endswith("_1") or p["id"].endswith("_7") or p["id"].endswith("_2") and "crossbar" in p["id"]:
            print(f"  {p['id']:24s} min={p['min']} max={p['max']} tris={p['n']}")

    scene["parts"] = kept_before + new_joint_parts + kept_after
    SCENE_PATH.write_text(json.dumps(scene, separators=(",", ":")), encoding="utf-8")
    print(f"\nUpdated {SCENE_PATH} ({SCENE_PATH.stat().st_size:,} bytes, {len(scene['parts'])} total parts, {len(new_joint_parts)} new PETG+TPU joint meshes).")


if __name__ == "__main__":
    main()
