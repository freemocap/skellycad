"""Render a 4-panel industrial design + cross-section verification sheet for R068."""
from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Patch, Rectangle

ROOT = Path(__file__).resolve().parents[5]
OUT_DIR = ROOT / "generated/enclosure/r068-multimaterial-tpu-corner"
OUT_PNG = OUT_DIR / "r068-multimaterial-overview.png"


def plot_dual_mesh(ax, petg: trimesh.Trimesh, tpu: trimesh.Trimesh, title: str, elev=28, azim=42):
    light = np.array([0.40, 0.55, 0.72])
    light /= np.linalg.norm(light)
    all_verts = []
    all_fc = []
    for mesh, color in ((petg, "#2D9E59"), (tpu, "#F4C032")):
        verts = mesh.vertices[mesh.faces]
        normals = mesh.face_normals
        intensity = np.clip(0.32 + 0.68 * np.abs(normals @ light), 0.25, 1.0)
        base_rgb = np.array(matplotlib.colors.to_rgb(color))
        fc = np.clip(base_rgb[None, :] * intensity[:, None], 0, 1)
        all_verts.append(verts)
        all_fc.append(fc)
    poly = Poly3DCollection(
        np.concatenate(all_verts, axis=0),
        facecolors=np.concatenate(all_fc, axis=0),
        linewidths=0.025,
        edgecolors=(0.08, 0.12, 0.10, 0.10),
    )
    ax.add_collection3d(poly)
    bmin = np.minimum(petg.bounds[0], tpu.bounds[0])
    bmax = np.maximum(petg.bounds[1], tpu.bounds[1])
    span = float(np.max(bmax - bmin))
    center = 0.5 * (bmin + bmax)
    ax.set_xlim(center[0] - span / 2, center[0] + span / 2)
    ax.set_ylim(center[1] - span / 2, center[1] + span / 2)
    ax.set_zlim(center[2] - span / 2, center[2] + span / 2)
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (mm)", fontsize=7.5)
    ax.set_ylabel("Y (mm)", fontsize=7.5)
    ax.set_zlabel("Z (mm)", fontsize=7.5)
    ax.tick_params(labelsize=6.5)
    ax.set_title(title, fontsize=9.0, fontweight="bold", pad=5)


def plot_section(ax, petg: trimesh.Trimesh, tpu: trimesh.Trimesh):
    # Bed-shifted coords: WALL=5.5 -> rail datum at (5.5, 5.5, 5.5).
    # Rail X centerline: Y = 15.5, Z = 15.5, rail starts at X = 25.5, screw at X = 45.5.
    origin = [0.0, 15.5, 0.0]
    normal = [0.0, 1.0, 0.0]
    for mesh, fill_c, edge_c in ((petg, "#2D9E59", "#14532d"), (tpu, "#F4C032", "#a16207")):
        sec = mesh.section(plane_origin=origin, plane_normal=normal)
        if sec is not None:
            for ent in sec.entities:
                pts = sec.vertices[ent.points]
                ax.fill(pts[:, 0], pts[:, 2], color=fill_c, alpha=0.55)
                ax.plot(pts[:, 0], pts[:, 2], color=edge_c, lw=1.2)

    # Real 80/20 20-2020 rail (X in [25.5..61.5], Z in [5.5..25.5])
    ax.add_patch(Rectangle((25.5, 5.5), 36.0, 20.0, facecolor="#cbd5e1", edgecolor="#475569", lw=1.0, alpha=0.42))
    # Bottom T-slot cavity (Z in [5.5+1.50 .. 5.5+6.34] = [7.0 .. 11.84])
    ax.add_patch(Rectangle((25.5, 7.0), 36.0, 4.84, facecolor="#f8fafc", edgecolor="#64748b", lw=0.7, ls="--"))
    # Center Ø4.19 mm bore (Z in [15.5-2.095 .. 15.5+2.095])
    ax.add_patch(Rectangle((25.5, 13.405), 36.0, 4.19, facecolor="#f8fafc", edgecolor="#64748b", lw=0.7, ls=":"))
    # Real 80/20 75-3581 M5x8 BHSCS + 3.0 mm T-nut at X = 43.5 (SCREW_OFFSET=38.0 + WALL=5.5), compressed seat 2.50 mm (Z_seat = 3.0)
    ax.add_patch(Rectangle((43.5 - 2.5, 3.0), 5.0, 8.0, facecolor="#1e293b", edgecolor="black", lw=0.8, alpha=0.88))
    ax.add_patch(Rectangle((43.5 - 4.75, 0.25), 9.5, 2.75, facecolor="#1e293b", edgecolor="black", lw=0.8, alpha=0.88))
    ax.add_patch(Rectangle((43.5 - 4.5, 7.0), 9.0, 3.0, facecolor="#475569", edgecolor="black", lw=0.8, alpha=0.92))

    ax.annotate("45° self-supporting\nØ3.90 PETG nib\nin Ø4.19 80/20 bore", xy=(27.5, 15.5), xytext=(37.0, 29.5),
                fontsize=7.0, fontweight="bold", color="#14532d",
                arrowprops=dict(arrowstyle="->", color="#14532d", lw=1.1),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#2D9E59", alpha=0.92))
    ax.annotate("Flush exterior 2.8 mm cbore\n(ZERO tunnel · Open hex access)\nStepped captive Ø4.7 TPU collar\n+ 1.0 TPU pad + 1.7 PETG seat",
                xy=(43.5, 2.5), xytext=(12.0, 47.0),
                fontsize=7.0, fontweight="bold", color="#0f172a",
                arrowprops=dict(arrowstyle="->", color="#0f172a", lw=1.1),
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#334155", alpha=0.94))
    ax.annotate("45° TPU slot rib\n(4.86 in 5.26)", xy=(33.5, 6.2), xytext=(44.0, 17.5),
                fontsize=7.0, fontweight="bold", color="#a16207",
                arrowprops=dict(arrowstyle="->", color="#a16207", lw=1.1),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#F4C032", alpha=0.92))
    ax.annotate("T-bar interlocked\n1.8 mm TPU foot", xy=(12.0, 1.8), xytext=(11.0, 35.5),
                fontsize=7.0, fontweight="bold", color="#a16207",
                arrowprops=dict(arrowstyle="->", color="#a16207", lw=1.1),
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#F4C032", alpha=0.92))

    ax.set_xlim(-2, 64)
    ax.set_ylim(-2, 64)
    ax.set_aspect("equal")
    ax.grid(True, linestyle=":", alpha=0.35)
    ax.set_xlabel("X along Rail X (mm)", fontsize=7.5)
    ax.set_ylabel("Z height from print bed (mm)", fontsize=7.5)
    ax.tick_params(labelsize=6.5)
    ax.set_title("Cross-Section (Y = 15.5 mm)\nw/ Official 80/20 20-2020 & 75-3581", fontsize=9.0, fontweight="bold", pad=5)


def main():
    petg = trimesh.load(str(OUT_DIR / "r068-corner-petg.stl"), force="mesh")
    tpu = trimesh.load(str(OUT_DIR / "r068-corner-tpu.stl"), force="mesh")
    c_petg = trimesh.load(str(OUT_DIR / "r068-test-coupon-petg.stl"), force="mesh")
    c_tpu = trimesh.load(str(OUT_DIR / "r068-test-coupon-tpu.stl"), force="mesh")

    fig = plt.figure(figsize=(16.0, 4.9), dpi=160)
    fig.patch.set_facecolor("white")

    ax1 = fig.add_subplot(1, 4, 1, projection="3d")
    plot_dual_mesh(ax1, petg, tpu, "R068 Open-Wrap Corner (Inside)\n45° Webs · 20³ Stop · TPU Pads", elev=28, azim=42)

    ax2 = fig.add_subplot(1, 4, 2, projection="3d")
    plot_dual_mesh(ax2, petg, tpu, "R068 Exterior View (6 Flush Ports)\nZero Tunnels · Recessed TPU Foot", elev=22, azim=-135)

    ax3 = fig.add_subplot(1, 4, 3, projection="3d")
    plot_dual_mesh(ax3, c_petg, c_tpu, "R068 Standalone Test Coupon\nClean L-Bracket (Support-Free)", elev=26, azim=42)

    ax4 = fig.add_subplot(1, 4, 4)
    plot_section(ax4, petg, tpu)

    legend_handles = [
        Patch(facecolor="#2D9E59", edgecolor="#14532d", label="Slot 4: Green PETG (4.5 mm structural walls, 20³ stop core, Ø3.90 nibs)"),
        Patch(facecolor="#F4C032", edgecolor="#a16207", label="Slot 3: Yellow 95A TPU (T-interlocked 1.0 mm pads, captive Ø4.7 grip collars, 45° ribs & foot)"),
        Patch(facecolor="#cbd5e1", edgecolor="#475569", label="Official 80/20 20-2020 rail & 75-3581 M5×8 BHSCS + T-nut"),
    ]
    fig.legend(handles=legend_handles, loc="lower center", ncol=3, fontsize=7.8, frameon=True, bbox_to_anchor=(0.5, 0.01))
    fig.suptitle(
        "R068 Support-Free Multi-Material 80/20 Corner & Standalone Coupon (Zero Roof Overhangs · T-Channel Interlocks · 6 Symmetric Flush Ports)",
        fontsize=11.0, fontweight="bold", y=0.98
    )
    fig.tight_layout(rect=[0, 0.08, 1, 0.93])
    fig.savefig(str(OUT_PNG), dpi=160)
    print(f"Saved {OUT_PNG}")


if __name__ == "__main__":
    main()
