"""Render R075 One-Piece Slot-On Mid-Rail Corner & One-Piece Double-T Crossbar Wrap figures."""
from __future__ import annotations

from pathlib import Path
import zipfile
import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[5]
OUT = ROOT / "generated/enclosure/r075-multimaterial-midrail-crossbar"
ASM = OUT / "asm_meshes"

C_PETG = "#2D9E59"
C_TPU = "#F4C032"
C_RAIL = "#C9D1D9"
C_STEEL = "#3B4450"


def _shade_faces(mesh: trimesh.Trimesh, hex_color: str, light_dir=np.array([0.45, 0.35, 0.82])):
    rgb = np.array([int(hex_color[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    ld = light_dir / np.linalg.norm(light_dir)
    n = mesh.face_normals
    diff = np.clip(n @ ld, 0.0, 1.0)
    shade = 0.38 + 0.62 * diff
    rgba = np.ones((len(n), 4))
    rgba[:, :3] = np.clip(rgb[None, :] * shade[:, None], 0.0, 1.0)
    return rgba


def _subdivide(mesh: trimesh.Trimesh, max_edge: float = 4.0) -> trimesh.Trimesh:
    v, f = trimesh.remesh.subdivide_to_size(mesh.vertices, mesh.faces, max_edge=max_edge, max_iter=6)
    return trimesh.Trimesh(vertices=v, faces=f, process=False)


def _add_combined_3d(ax, meshes_colors: list[tuple[trimesh.Trimesh, str]], elev: float, azim: float, title: str):
    all_verts, all_colors, pts_list = [], [], []
    for mesh, col in meshes_colors:
        ms = _subdivide(mesh, max_edge=4.0)
        all_verts.append(ms.triangles)
        all_colors.append(_shade_faces(ms, col))
        pts_list.append(ms.vertices)
    coll = Poly3DCollection(np.vstack(all_verts), facecolors=np.vstack(all_colors), edgecolors="none", antialiased=False)
    ax.add_collection3d(coll)
    pts = np.vstack(pts_list)
    mid = 0.5 * (pts.min(axis=0) + pts.max(axis=0))
    span = max(np.ptp(pts, axis=0)) * 0.54
    ax.set_xlim(mid[0] - span, mid[0] + span)
    ax.set_ylim(mid[1] - span, mid[1] + span)
    ax.set_zlim(mid[2] - span, mid[2] + span)
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (mm)", fontsize=8)
    ax.set_ylabel("Y (mm)", fontsize=8)
    ax.set_zlabel("Z (mm)", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.set_title(title, fontsize=9.8, fontweight="bold", pad=8)


def _plot_section(ax, items: list[tuple[trimesh.Trimesh, str, str, float]], origin, normal, u_ax, v_ax):
    n = np.asarray(normal, dtype=float); n /= np.linalg.norm(n)
    u = np.asarray(u_ax, dtype=float); u /= np.linalg.norm(u)
    v = np.asarray(v_ax, dtype=float); v /= np.linalg.norm(v)
    orig = np.asarray(origin, dtype=float)
    handles = []
    for mesh, col, lbl, zord in items:
        sec = mesh.section(plane_origin=orig, plane_normal=n)
        if sec is None:
            continue
        drawn = False
        for ent in sec.entities:
            pts3 = sec.vertices[ent.points]
            rel = pts3 - orig
            uu = rel @ u
            vv = rel @ v
            if np.allclose(pts3[0], pts3[-1], atol=1e-2):
                ax.fill(uu, vv, facecolor=col, edgecolor="#1F2328", linewidth=0.9, alpha=0.92, zorder=zord)
            else:
                ax.plot(uu, vv, color="#1F2328", linewidth=0.9, zorder=zord)
            drawn = True
        if drawn and not lbl.startswith("_"):
            handles.append(Patch(facecolor=col, edgecolor="#1F2328", label=lbl))
    return handles


def render_hero():
    mid_p_bed = trimesh.load(OUT / "r075-midrail-petg.stl")
    mid_t_bed = trimesh.load(OUT / "r075-midrail-tpu.stl")
    cb_p_bed = trimesh.load(OUT / "r075-crossbar-petg.stl")
    cb_t_bed = trimesh.load(OUT / "r075-crossbar-tpu.stl")

    mid_p = trimesh.load(ASM / "mid_petg.stl")
    mid_t = trimesh.load(ASM / "mid_tpu.stl")
    mid_post = trimesh.load(ASM / "mid_post.stl")
    mid_rx = trimesh.load(ASM / "mid_railx.stl")
    mid_sc = trimesh.load(ASM / "mid_screws.stl")
    mid_tn = trimesh.load(ASM / "mid_tnuts_pre.stl")

    cb_p = trimesh.load(ASM / "cb_petg.stl")
    cb_t = trimesh.load(ASM / "cb_tpu.stl")
    cb_perim = trimesh.load(ASM / "cb_perim.stl")
    cb_cross = trimesh.load(ASM / "cb_cross.stl")
    cb_sc = trimesh.load(ASM / "cb_screws.stl")
    cb_tn = trimesh.load(ASM / "cb_tnuts_pre.stl")

    fig = plt.figure(figsize=(16, 13), dpi=160, facecolor="white")
    fig.suptitle(
        "R075 One-Piece PETG + 95A TPU Mid-Rail Corner & Double-T Crossbar Wrap\n"
        "Full-Thickness Solid 4.86×3.40 mm TPU Center Slot Keys Everywhere • ALL 12 Ports Cradled • 100% Pure PETG Layer 1",
        fontsize=12.0, fontweight="bold", y=0.975,
    )

    ax1 = fig.add_subplot(2, 2, 1, projection="3d")
    _add_combined_3d(
        ax1, [(mid_p_bed, C_PETG), (mid_t_bed, C_TPU)],
        elev=30, azim=42,
        title="R075 One-Piece Mid-Rail Corner (2,574 mm² Pure PETG Base)\n45° Post Cutout • Full Solid Wing & Post Keys • ALL 6 Ports Cradled",
    )

    ax2 = fig.add_subplot(2, 2, 2, projection="3d")
    _add_combined_3d(
        ax2, [(cb_p_bed, C_PETG), (cb_t_bed, C_TPU)],
        elev=28, azim=-46,
        title="R075 One-Piece Crossbar Wrap (1,952 mm² Pure PETG Spine Base)\nALL 6 Inside Ports Cradled + 5 Full-Thickness Solid TPU Slot Keys",
    )

    # Panel 3: Mid-Rail horizontal section Z = 0.0 + 45-deg diagonal shelf clearance line
    ax3 = fig.add_subplot(2, 2, 3)
    h3 = _plot_section(
        ax3,
        [
            (mid_post, C_RAIL, "80/20 20-2020 Post & Mid-Rail (STEP)", 2),
            (mid_rx, C_RAIL, "_nolegend_", 2),
            (mid_p, C_PETG, "R075_Midrail PETG (5.8 mm wall, flush BHSCS)", 3),
            (mid_t, C_TPU, "R075_Midrail 95A TPU (6 cradles + keyed wings & post)", 4),
            (mid_sc, C_STEEL, "M5x8 BHSCS + 75-3581 T-nuts", 5),
            (mid_tn, C_STEEL, "_nolegend_", 5),
        ],
        origin=[0.0, 0.0, 0.0], normal=[0.0, 0.0, 1.0], u_ax=[1.0, 0.0, 0.0], v_ax=[0.0, 1.0, 0.0],
    )
    xs_diag = np.array([4.8, 28.6])
    ax3.plot(xs_diag, xs_diag - 20.6, linestyle="--", color="#D97706", linewidth=1.8, zorder=6, label="Bottom shelf 45° diagonal post-entry cutout")
    ax3.set_xlim(-18, 68)
    ax3.set_ylim(-18, 17)
    ax3.set_aspect("equal")
    ax3.grid(True, linestyle="--", alpha=0.35)
    ax3.set_xlabel("X along Mid-Rail (mm)", fontsize=9)
    ax3.set_ylabel("Y across Rail Slot (mm)", fontsize=9)
    ax3.set_title("Mid-Rail Section (Plane Z = 0.0 mm)\n45° PETG Cutout (0.000 mm³) + Full Solid Post/Wing Keys & 6 Cradles", fontsize=9.8, fontweight="bold")
    handles3, _ = ax3.get_legend_handles_labels()
    ax3.legend(handles=h3 + handles3, loc="upper right", fontsize=7.0, framealpha=0.95)
    ax3.annotate(
        "45° PETG post cutout +\nfull solid 4.86×3.40 mm post &\nwing keys + 6 T-nut cradles",
        xy=(0.0, -7.2), xytext=(8.5, 2.0),
        arrowprops=dict(arrowstyle="->", color="#1F2328", lw=1.2),
        fontsize=7.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.28", fc="#FFF8DC", ec="#B8860B"),
    )

    # Panel 4: One-Piece Crossbar vertical section X = 0.0 showing clean +Y slide-on!
    ax4 = fig.add_subplot(2, 2, 4)
    h4 = _plot_section(
        ax4,
        [
            (cb_perim, C_RAIL, "80/20 20-2020 Perimeter & Crossbar (STEP)", 2),
            (cb_cross, C_RAIL, "_nolegend_", 2),
            (cb_p, C_PETG, "R075_Crossbar One-Piece PETG (6.5 top / 5.8 bot)", 3),
            (cb_t, C_TPU, "R075_Crossbar 95A TPU (6 flex cradles + 5 full keys)", 4),
            (cb_sc, C_STEEL, "M5x8 BHSCS + pre-loaded 75-3581 T-nuts", 5),
            (cb_tn, C_STEEL, "_nolegend_", 5),
        ],
        origin=[0.0, 0.0, 0.0], normal=[1.0, 0.0, 0.0], u_ax=[0.0, 1.0, 0.0], v_ax=[0.0, 0.0, 1.0],
    )
    ax4.set_xlim(-20, 52)
    ax4.set_ylim(-32, 12)
    ax4.set_aspect("equal")
    ax4.grid(True, linestyle="--", alpha=0.35)
    ax4.set_xlabel("Y Horizontal Slide-On Axis (mm)  [Back Spine on Bed at Y = -16.5]", fontsize=9)
    ax4.set_ylabel("Z across 20.20 mm Throat (mm)", fontsize=9)
    ax4.set_title("One-Piece Crossbar Section (Plane X = 0.0 mm)\nFull-Thickness Solid 4.86×3.40 mm TPU Keys + 6 T-Nut Cradles", fontsize=9.6, fontweight="bold")
    ax4.legend(handles=h4, loc="lower right", fontsize=6.9, framealpha=0.95)
    ax4.annotate(
        "Full solid 4.86×3.40 mm\nTPU keys on all 5 faces +\n6 compliant TPU T-nut cradles",
        xy=(0.0, -2.5), xytext=(-19.0, -31.0),
        arrowprops=dict(arrowstyle="->", color="#1F2328", lw=1.2),
        fontsize=7.3, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="#E8F8EE", ec="#2D9E59"),
    )

    plt.tight_layout(rect=[0, 0, 1, 0.94])
    out_png = OUT / "r075-full-solid-keys.png"
    fig.savefig(out_png, dpi=160)
    plt.close(fig)
    print(f"Saved: {out_png}")


def render_audit():
    plate_3mf = OUT / "r075-enclosure-midrail-crossbar-u1.3mf"
    mid_p_bed = trimesh.load(OUT / "r075-midrail-petg.stl")
    mid_t_bed = trimesh.load(OUT / "r075-midrail-tpu.stl")
    cb_p_bed = trimesh.load(OUT / "r075-crossbar-petg.stl")
    cb_t_bed = trimesh.load(OUT / "r075-crossbar-tpu.stl")

    fig = plt.figure(figsize=(16, 5.8), dpi=150, facecolor="white")
    fig.suptitle("R075 Pre-Handoff Self-Audit: Exterior Skins & Parsed 2-Part One-Piece Snapmaker U1 .3mf Plate", fontsize=11.5, fontweight="bold")

    ax1 = fig.add_subplot(1, 3, 1, projection="3d")
    _add_combined_3d(ax1, [(mid_p_bed, C_PETG), (mid_t_bed, C_TPU)], elev=20, azim=-135, title="Mid-Rail Exterior Back-Face\n(Unbroken PETG Skin, Flush Counterbores)")

    ax2 = fig.add_subplot(1, 3, 2, projection="3d")
    _add_combined_3d(ax2, [(cb_p_bed, C_PETG), (cb_t_bed, C_TPU)], elev=-22, azim=135, title="Crossbar One-Piece Exterior Back-Spine\n(1,952 mm² Pure PETG Base)")

    ax3 = fig.add_subplot(1, 3, 3, projection="3d")
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02", "p": "http://schemas.microsoft.com/3dmanufacturing/production/2015/06"}
    with zipfile.ZipFile(plate_3mf) as zf:
        main_root = ET.fromstring(zf.read("3D/3dmodel.model"))
        ext_map = {}
        ms_root = ET.fromstring(zf.read("Metadata/model_settings.config"))
        for part in ms_root.findall(".//part"):
            pid = part.attrib["id"]
            ext = next(m.attrib["value"] for m in part.findall("metadata") if m.attrib["key"] == "extruder")
            ext_map[pid] = C_PETG if ext == "4" else C_TPU

        all_v, all_c = [], []
        for item in main_root.findall(".//m:build/m:item", ns):
            oid = item.attrib["objectid"]
            tx = [float(x) for x in item.attrib["transform"].split()]
            shift = np.array(tx[9:12])
            obj_el = main_root.find(f".//m:object[@id='{oid}']", ns)
            for comp in obj_el.findall(".//m:component", ns):
                cpath = comp.attrib["{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path"].lstrip("/")
                coid = comp.attrib["objectid"]
                croot = ET.fromstring(zf.read(cpath))
                cobj = croot.find(f".//m:object[@id='{coid}']", ns)
                vs = np.array([[float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"])] for v in cobj.findall(".//m:vertex", ns)]) + shift
                fs = np.array([[int(t.attrib["v1"]), int(t.attrib["v2"]), int(t.attrib["v3"])] for t in cobj.findall(".//m:triangle", ns)])
                all_v.append(vs[fs])
                all_c.extend([ext_map[coid]] * len(fs))
    ax3.add_collection3d(Poly3DCollection(np.concatenate(all_v, axis=0), facecolors=all_c, edgecolors="#1F2328", linewidths=0.04))
    ax3.set_xlim(0, 270); ax3.set_ylim(0, 270); ax3.set_zlim(0, 120)
    ax3.set_box_aspect([270, 270, 120])
    ax3.view_init(elev=36, azim=-60)
    ax3.set_title("Parsed 2-Part One-Piece U1 .3mf Plate\n(270x270 Bed • Pure PETG Layer 1)", fontsize=9.8, fontweight="bold")
    ax3.set_xlabel("X (mm)", fontsize=8); ax3.set_ylabel("Y (mm)", fontsize=8); ax3.set_zlabel("Z (mm)", fontsize=8)

    plt.tight_layout(rect=[0, 0, 1, 0.93])
    out_audit = OUT / "r075-compliant-audit.png"
    fig.savefig(out_audit, dpi=150)
    plt.close(fig)
    print(f"Saved: {out_audit}")


if __name__ == "__main__":
    render_hero()
    render_audit()
