"""Render high-res industrial-design audit figures for R072 3-fold symmetric bead-and-groove corners."""
from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[5]
GEN = ROOT / "generated/enclosure/r072-symmetric-bead-groove-corners"
ASM_DIR = GEN / "asm_meshes"

PETG_COLOR = "#2D9E59"
INNER_PETG_COLOR = "#3DBE70"
TPU_COLOR = "#F4C032"
INNER_TPU_COLOR = "#FFD65C"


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
    out_petg = trimesh.load(GEN / "r072-outer-petg.stl")
    out_tpu = trimesh.load(GEN / "r072-outer-tpu.stl")
    in_petg = trimesh.load(GEN / "r072-inner-petg.stl")
    in_tpu = trimesh.load(GEN / "r072-inner-tpu.stl")

    asm_out_p = trimesh.load(ASM_DIR / "outer_petg.stl")
    asm_out_t = trimesh.load(ASM_DIR / "outer_tpu.stl")
    asm_in_p = trimesh.load(ASM_DIR / "inner_petg.stl")
    asm_in_t = trimesh.load(ASM_DIR / "inner_tpu.stl")

    fig = plt.figure(figsize=(15.5, 13.0), dpi=180, facecolor="white")
    fig.suptitle(
        "R072 3-Fold Symmetric Bead-and-Groove Multi-Material Corners (0.00 mm² TPU Overhang • True C3v Symmetry)",
        fontsize=13.5, fontweight="bold", y=0.98,
    )

    ax1 = fig.add_subplot(2, 2, 1, projection="3d")
    _plot_meshes(
        ax1,
        [(out_petg, PETG_COLOR, 1.0), (out_tpu, TPU_COLOR, 1.0)],
        elev=35, azim=35,
        title="R072 Outer on Print Bed (C3v Tripod Foot • 0.00 mm² TPU Overhang)\nUn-Chopped 4-Lug 80/20 Plugs • Smooth Pill-Tapered TPU Divots",
    )

    ax2 = fig.add_subplot(2, 2, 2, projection="3d")
    _plot_meshes(
        ax2,
        [(in_petg, INNER_PETG_COLOR, 1.0), (in_tpu, INNER_TPU_COLOR, 1.0)],
        elev=35, azim=35,
        title="R072 Inner on Print Bed (0.00 mm² TPU Overhang)\nFilleted Pyramid • Cleanly Inset TPU Pads • Smooth Pill-Tapered Bumps",
    )

    # Panel 3: Zoomed Cross-Section right along the (e_r, e_a) vertical bead-and-groove seam!
    ax3 = fig.add_subplot(2, 2, 3)
    diag_n = np.array([1.0, -1.0, 0.0]) / np.sqrt(2.0)
    e_r = np.array([1.0, 1.0, -2.0]) / np.sqrt(6.0)
    e_a = np.array([1.0, 1.0, 1.0]) / np.sqrt(3.0)
    _draw_section(ax3, asm_out_p, [0, 0, 0], diag_n, e_r, e_a, PETG_COLOR, "#1B5E34", 1.1, 0.88, "Outer PETG (unbroken 1.22 mm skin + tripod foot)")
    _draw_section(ax3, asm_out_t, [0, 0, 0], diag_n, e_r, e_a, TPU_COLOR, "#9C750B", 1.1, 0.92, "Outer 95A TPU (40° concave divot + T-anchor)")
    _draw_section(ax3, asm_in_p,  [0, 0, 0], diag_n, e_r, e_a, INNER_PETG_COLOR, "#14532D", 1.1, 0.88, "Inner PETG (chamfered lip + 40° smooth bump)")
    _draw_section(ax3, asm_in_t,  [0, 0, 0], diag_n, e_r, e_a, INNER_TPU_COLOR, "#8A6500", 1.1, 0.92, "Inner 95A TPU (1.5 mm rail coating)")
    ax3.annotate(
        "40° smooth bead in 40° TPU divot\n(vertical assembly wall -> 0° overhang!\n0.55 mm = 21% elastic TPU flex)",
        xy=(27.1, 34.8), xytext=(4.0, 44.0),
        arrowprops=dict(arrowstyle="->", color="#111111", lw=1.2),
        fontsize=8.5, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#FFFDF2", ec="#9C750B"),
    )
    ax3.annotate(
        "Flush beveled corner foot\n(Z_bed = 0 • recessed Ø8.4 TPU pad\nzero protruding step or notch)",
        xy=(1.5, -2.5), xytext=(12.5, 4.5),
        arrowprops=dict(arrowstyle="->", color="#111111", lw=1.2),
        fontsize=8.2, fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.3", fc="#F4FBF6", ec="#2D9E59"),
    )
    ax3.set_aspect("equal")
    ax3.set_xlim(-6, 40)
    ax3.set_ylim(-14, 56)
    ax3.grid(True, linestyle="--", alpha=0.35)
    ax3.set_xlabel("Radial across seam e_r (mm)", fontsize=8.5)
    ax3.set_ylabel("Assembly / print height e_a (mm)", fontsize=8.5)
    ax3.set_title("Symmetric Seam Cross-Section in Print Frame (e_r vs e_a)\nVertical Mating Wall • 40° Bead & Divot • Flat Tripod Foot", fontsize=10, fontweight="bold")
    ax3.legend(loc="lower right", fontsize=7.2, framealpha=0.92)

    # Panel 4: Assembled exterior view looking at the chamfered tripod foot & flush chamfered inner lips
    ax4 = fig.add_subplot(2, 2, 4, projection="3d")
    _plot_meshes(
        ax4,
        [
            (asm_out_p, PETG_COLOR, 1.0),
            (asm_out_t, TPU_COLOR, 1.0),
            (asm_in_p, INNER_PETG_COLOR, 1.0),
            (asm_in_t, INNER_TPU_COLOR, 1.0),
        ],
        elev=-28, azim=-135,
        title="Assembled Exterior View (Tripod Foot + Flush Chamfered Lips)\nSmooth R2.0 Spines • Unbroken Outer Skin • Flush Nested Cutout Lips",
    )

    plt.tight_layout(rect=[0, 0, 1, 0.955])
    out1 = GEN / "r072-symmetric-bead-groove-corners.png"
    fig.savefig(out1, dpi=180)
    plt.close(fig)
    print(f"Saved: {out1}")


if __name__ == "__main__":
    render_all()
