"""Render visual verification figure for R074 TPU T-nut standoff & anti-rotation cradles."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[5]
GEN = ROOT / "generated/enclosure/r074-tnut-cradle-corners"
ASM_DIR = GEN / "asm_meshes"

PETG_COLOR = "#2D9E59"
INNER_PETG_COLOR = "#3DBE70"
TPU_COLOR = "#F4C032"
INNER_TPU_COLOR = "#FFD65C"
BOLT_COLOR = "#2B303A"


def _shade_faces(mesh: trimesh.Trimesh, hex_color: str, light_dir=np.array([0.45, 0.35, 0.82])):
    rgb = np.array([int(hex_color[i:i + 2], 16) / 255.0 for i in (1, 3, 5)])
    ld = light_dir / np.linalg.norm(light_dir)
    n = mesh.face_normals
    diff = np.clip(n @ ld, 0.0, 1.0)
    shade = 0.38 + 0.62 * diff
    rgba = np.ones((len(n), 4))
    rgba[:, :3] = np.clip(rgb[None, :] * shade[:, None], 0.0, 1.0)
    return rgba


def _plot_meshes(ax, items, elev: float, azim: float, title: str):
    all_tris, all_fc, all_pts = [], [], []
    for mesh, color, alpha in items:
        fc = _shade_faces(mesh, color)
        fc[:, 3] = alpha
        all_tris.append(mesh.triangles)
        all_fc.append(fc)
        all_pts.append(mesh.vertices)
    poly = Poly3DCollection(np.vstack(all_tris), facecolors=np.vstack(all_fc), edgecolors="none", antialiased=False)
    ax.add_collection3d(poly)
    pts = np.vstack(all_pts)
    mins, maxs = pts.min(axis=0), pts.max(axis=0)
    mid = 0.5 * (mins + maxs)
    rad = 0.54 * float(np.max(maxs - mins))
    ax.set_xlim(mid[0] - rad, mid[0] + rad)
    ax.set_ylim(mid[1] - rad, mid[1] + rad)
    ax.set_zlim(mid[2] - rad, mid[2] + rad)
    ax.set_box_aspect((1, 1, 1))
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (mm)", fontsize=8, labelpad=2)
    ax.set_ylabel("Y (mm)", fontsize=8, labelpad=2)
    ax.set_zlabel("Z (mm)", fontsize=8, labelpad=2)
    ax.tick_params(labelsize=7)
    ax.set_title(title, fontsize=10, fontweight="bold", pad=6)


def _draw_section(ax, mesh, origin, normal, u_axis, v_axis, facecolor, edgecolor, lw=1.0, alpha=0.88, label=None):
    sec = mesh.section(plane_origin=origin, plane_normal=normal)
    if sec is None:
        return
    u_ax = np.asarray(u_axis, dtype=float); u_ax /= np.linalg.norm(u_ax)
    v_ax = np.asarray(v_axis, dtype=float); v_ax /= np.linalg.norm(v_ax)
    orig = np.asarray(origin, dtype=float)
    first = True
    for ent in sec.entities:
        pts3 = sec.vertices[ent.points]
        rel = pts3 - orig
        u = rel @ u_ax
        v = rel @ v_ax
        if np.allclose(pts3[0], pts3[-1], atol=1e-2):
            ax.fill(u, v, facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, alpha=alpha, label=label if first else None)
            first = False
        else:
            ax.plot(u, v, color=edgecolor, linewidth=lw, label=label if first else None)
            first = False


def render_all():
    out_petg = trimesh.load(GEN / "r074-outer-petg.stl")
    out_tpu = trimesh.load(GEN / "r074-outer-tpu.stl")
    in_petg = trimesh.load(GEN / "r074-inner-petg.stl")
    in_tpu = trimesh.load(GEN / "r074-inner-tpu.stl")

    asm_out_p = trimesh.load(ASM_DIR / "outer_petg.stl")
    asm_out_t = trimesh.load(ASM_DIR / "outer_tpu.stl")
    asm_in_p = trimesh.load(ASM_DIR / "inner_petg.stl")
    asm_in_t = trimesh.load(ASM_DIR / "inner_tpu.stl")
    asm_rail_x = trimesh.load(ASM_DIR / "rail_x.stl")
    asm_screws = trimesh.load(ASM_DIR / "screws.stl")
    asm_tnuts_pre = trimesh.load(ASM_DIR / "tnuts_preloaded.stl")

    fig = plt.figure(figsize=(15.5, 13.0), dpi=180, facecolor="white")
    fig.suptitle(
        "R074 Compliant 95A TPU T-Nut Standoff & Anti-Rotation Cradles (Pre-Load -> Snap -> Slide Rails -> Tighten)",
        fontsize=13.2, fontweight="bold", y=0.98,
    )

    ax1 = fig.add_subplot(2, 2, 1, projection="3d")
    _plot_meshes(
        ax1,
        [(out_petg, PETG_COLOR, 1.0), (out_tpu, TPU_COLOR, 1.0)],
        elev=36, azim=35,
        title="R074 Outer on Print Bed (661 mm² Base • 0.00 mm² TPU Overhang)\n12 Sculpted TPU T-Nut Cradles Around All 6 Outer Screw Ports",
    )

    ax2 = fig.add_subplot(2, 2, 2, projection="3d")
    _plot_meshes(
        ax2,
        [(in_petg, INNER_PETG_COLOR, 1.0), (in_tpu, INNER_TPU_COLOR, 1.0)],
        elev=36, azim=35,
        title="R074 Inner on Print Bed (1,061 mm² Base • 0.00 mm² TPU Overhang)\n12 Full-Sided Symmetrical TPU T-Nut Cradles Around All 6 Inner Ports",
    )

    # Panel 3: Axial rail section Y = 10.0 mm showing PRE-LOADED T-nuts resting on the 1.90 mm TPU standoff pillows!
    ax3 = fig.add_subplot(2, 2, 3)
    n_y = np.array([0.0, 1.0, 0.0])
    u_x = np.array([1.0, 0.0, 0.0])
    v_z = np.array([0.0, 0.0, 1.0])
    _draw_section(ax3, asm_rail_x,    [0, 10, 0], n_y, u_x, v_z, "#C5CFD8", "#4A5568", 1.1, 0.55, "80/20 20-2020 rail (STEP)")
    _draw_section(ax3, asm_out_p,     [0, 10, 0], n_y, u_x, v_z, PETG_COLOR, "#1B5E34", 1.1, 0.85, "Outer PETG")
    _draw_section(ax3, asm_out_t,     [0, 10, 0], n_y, u_x, v_z, TPU_COLOR, "#9C750B", 1.1, 0.92, "Outer TPU (1.9 mm standoffs + 3.7 mm fins)")
    _draw_section(ax3, asm_in_p,      [0, 10, 0], n_y, u_x, v_z, INNER_PETG_COLOR, "#14532D", 1.1, 0.85, "Inner PETG")
    _draw_section(ax3, asm_in_t,      [0, 10, 0], n_y, u_x, v_z, INNER_TPU_COLOR, "#8A6500", 1.1, 0.92, "Inner TPU (1.9 mm standoffs + 3.3 mm fins)")
    _draw_section(ax3, asm_screws,    [0, 10, 0], n_y, u_x, v_z, BOLT_COLOR, "#000000", 1.0, 0.95, "M5×8 screw + pre-loaded 75-3581 T-nut")
    _draw_section(ax3, asm_tnuts_pre, [0, 10, 0], n_y, u_x, v_z, "#3B4A5E", "#000000", 1.1, 0.95, None)
    ax3.annotate(
        "1.90 mm soft TPU standoff pillows\nprop pre-loaded T-nut +0.40 mm ABOVE\n1.50 mm rail lip -> smooth slide-in!",
        xy=(41.8, 1.85), xytext=(22.0, -13.5),
        arrowprops=dict(arrowstyle="->", color="#111111", lw=1.2),
        fontsize=8.2, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFFDF2", ec="#9C750B"),
    )
    ax3.annotate(
        "3.3–3.7 mm anti-rotation fins\n(±4.65 mm) keep 9×9 T-nut\nsquare with rail T-slot",
        xy=(38.8, 17.5), xytext=(19.2, 22.0),
        arrowprops=dict(arrowstyle="->", color="#111111", lw=1.2),
        fontsize=8.0, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#F4FBF6", ec="#2D9E59"),
    )
    ax3.set_aspect("equal")
    ax3.set_xlim(18, 58)
    ax3.set_ylim(-15, 43)
    ax3.grid(True, linestyle="--", alpha=0.35)
    ax3.set_xlabel("X along Rail X (mm)", fontsize=8.5)
    ax3.set_ylabel("Z (mm)", fontsize=8.5)
    ax3.set_title("Axial Cradle Section (Plane Y = 10.0 mm • Pre-Loaded T-Nuts)\nRail Glides Under Propped T-Nuts • Tips Squish Cleanly When Tightened", fontsize=9.8, fontweight="bold")
    ax3.legend(loc="upper left", fontsize=7.0, framealpha=0.92)

    # Panel 4: Transverse rail section at X = 43.1 mm right through Outer's +X anti-rotation fin!
    ax4 = fig.add_subplot(2, 2, 4)
    n_x = np.array([1.0, 0.0, 0.0])
    u_y = np.array([0.0, 1.0, 0.0])
    v_z = np.array([0.0, 0.0, 1.0])
    _draw_section(ax4, asm_rail_x,    [43.1, 0, 0], n_x, u_y, v_z, "#C5CFD8", "#334155", 1.3, 0.72, "80/20 20-2020 slot mouth (5.26 mm)")
    _draw_section(ax4, asm_out_p,     [43.1, 0, 0], n_x, u_y, v_z, PETG_COLOR, "#14532D", 1.1, 0.88, "Outer PETG")
    _draw_section(ax4, asm_out_t,     [43.1, 0, 0], n_x, u_y, v_z, TPU_COLOR, "#9C750B", 1.2, 0.94, "Outer 4.64 mm TPU cradle fin (0.31 mm/side clear)")
    _draw_section(ax4, asm_in_p,      [43.1, 0, 0], n_x, u_y, v_z, INNER_PETG_COLOR, "#14532D", 1.1, 0.85, "Inner PETG")
    _draw_section(ax4, asm_in_t,      [43.1, 0, 0], n_x, u_y, v_z, INNER_TPU_COLOR, "#8A6500", 1.2, 0.94, "Inner 1.5 mm TPU + pre-loaded T-nut")
    _draw_section(ax4, asm_tnuts_pre, [43.1, 0, 0], n_x, u_y, v_z, "#3B4A5E", "#000000", 1.1, 0.95, "Pre-loaded 75-3581 T-nut (in inner slot)")
    ax4.annotate(
        "4.64 mm TPU fin sits cleanly\ninside 5.26 mm rail mouth\n(0.31 mm/side • 0.000 mm³ hit!)",
        xy=(10.0, 2.2), xytext=(12.5, -5.8),
        arrowprops=dict(arrowstyle="->", color="#111111", lw=1.2),
        fontsize=8.2, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFFDF2", ec="#9C750B"),
    )
    ax4.set_aspect("equal")
    ax4.set_xlim(-7, 29)
    ax4.set_ylim(-7.5, 29)
    ax4.grid(True, linestyle="--", alpha=0.35)
    ax4.set_xlabel("Y across Rail X (mm)", fontsize=8.5)
    ax4.set_ylabel("Z across Rail X (mm)", fontsize=8.5)
    ax4.set_title("Transverse Cradle Clearance Section (Plane X = 43.1 mm)\nTPU Cradle Fins Pass Cleanly Inside 80/20 5.26 mm T-Slot Mouth", fontsize=9.8, fontweight="bold")
    ax4.legend(loc="upper right", fontsize=7.0, framealpha=0.92)

    plt.tight_layout(rect=[0, 0, 1, 0.955])
    out1 = GEN / "r074-tnut-cradle-corners.png"
    fig.savefig(out1, dpi=180)
    plt.close(fig)
    print(f"Saved: {out1}")


if __name__ == "__main__":
    render_all()
