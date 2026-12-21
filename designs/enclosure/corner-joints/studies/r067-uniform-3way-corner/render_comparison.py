"""Render a side-by-side comparison of Legacy Asymmetric Pyramid vs Symmetric R067 Pyramid."""
from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[5]
OLD_STL = ROOT / "generated/corner-bracket/r001-six-screws/Corner_3way_90deg_2020_6_screws.stl"
NEW_STL = ROOT / "generated/enclosure/r067-uniform-3way-corner/r067-enclosure-corner-3way-6screw.stl"
OUT_PNG = ROOT / "generated/enclosure/r067-uniform-3way-corner/r067-before-after.png"


def load_canonical(path: Path) -> trimesh.Trimesh:
    m = trimesh.load(str(path), force="mesh")
    m.vertices = m.vertices - m.bounds[0]
    v = m.vertices.copy()
    m.vertices[:, 0] = 55.0 - v[:, 0]
    m.vertices[:, 1] = v[:, 1]
    m.vertices[:, 2] = 55.0 - v[:, 2]
    m.fix_normals()
    return m


def plot_mesh_3d(ax, mesh: trimesh.Trimesh, title: str, color="#24809e", elev=26, azim=42):
    verts = mesh.vertices[mesh.faces]
    normals = mesh.face_normals
    light = np.array([0.42, 0.55, 0.72])
    light /= np.linalg.norm(light)
    intensity = np.clip(0.32 + 0.68 * np.abs(normals @ light), 0.25, 1.0)
    base_rgb = np.array(matplotlib.colors.to_rgb(color))
    fc = np.clip(base_rgb[None, :] * intensity[:, None], 0, 1)
    poly = Poly3DCollection(verts, facecolors=fc, linewidths=0.04, edgecolors=(0.1, 0.15, 0.2, 0.14))
    ax.add_collection3d(poly)
    ax.set_xlim(0, 55)
    ax.set_ylim(0, 55)
    ax.set_zlim(0, 55)
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_xlabel("X (mm)", fontsize=7.5)
    ax.set_ylabel("Y (mm)", fontsize=7.5)
    ax.set_zlabel("Z (mm)", fontsize=7.5)
    ax.tick_params(labelsize=6.5)
    ax.set_title(title, fontsize=9.0, fontweight="bold", pad=5)


def main():
    old_m = load_canonical(OLD_STL)
    new_m = load_canonical(NEW_STL)

    fig = plt.figure(figsize=(14.8, 5.2), dpi=160)
    fig.patch.set_facecolor("white")

    ax1 = fig.add_subplot(1, 3, 1, projection="3d")
    plot_mesh_3d(ax1, old_m, "Legacy Corner (38.5 cm³)\nUnbalanced 35/44 mm · 10/5 mm Bores", color="#7c8a99", elev=26, azim=42)

    ax2 = fig.add_subplot(1, 3, 2, projection="3d")
    plot_mesh_3d(ax2, new_m, "R067 Balanced Symmetric Corner (39.8 cm³)\nAll 6 Holes at D=44.5 mm (7.8 | 5.7 | 7.8 mm)", color="#24809e", elev=26, azim=42)

    # Panel 3: Cross-section at Z = 10 mm showing BOTH symmetric bores on the 45-deg XY bevel face!
    ax3 = fig.add_subplot(1, 3, 3)
    sec = new_m.section(plane_origin=[0.0, 0.0, 10.0], plane_normal=[0.0, 0.0, 1.0])
    if sec is not None:
        for ent in sec.entities:
            pts = sec.vertices[ent.points]
            ax3.fill(pts[:, 0], pts[:, 1], color="#24809e", alpha=0.38)
            ax3.plot(pts[:, 0], pts[:, 1], color="#103a49", lw=1.3)
    # Draw Rail X (X in [20..55], Y in [0..20]) and Rail Y (X in [0..20], Y in [20..55])
    ax3.add_patch(Rectangle((20.0, 0.0), 35.0, 20.0, facecolor="#cbd5e1", edgecolor="#475569", lw=1.0, alpha=0.45))
    ax3.add_patch(Rectangle((0.0, 20.0), 20.0, 35.0, facecolor="#cbd5e1", edgecolor="#475569", lw=1.0, alpha=0.45))
    # 80/20 20-2020 T-slots (depth 6.34 mm, lip 1.50 mm)
    ax3.add_patch(Rectangle((20.0, 13.66), 35.0, 4.84, facecolor="#f8fafc", edgecolor="#64748b", lw=0.7, ls="--"))
    ax3.add_patch(Rectangle((13.66, 20.0), 4.84, 35.0, facecolor="#f8fafc", edgecolor="#64748b", lw=0.7, ls="--"))
    # Two symmetric 75-3581 M5x8 BHSCS + 3.0 mm T-nuts at (44.5, 20) and (20, 44.5)
    # Rail X bore at X=44.5, seat at Y=22.5
    ax3.add_patch(Rectangle((44.5 - 2.5, 14.5), 5.0, 8.0, facecolor="#1e293b", edgecolor="black", lw=0.8, alpha=0.9))
    ax3.add_patch(Rectangle((44.5 - 4.75, 22.5), 9.5, 2.75, facecolor="#1e293b", edgecolor="black", lw=0.8, alpha=0.9))
    ax3.add_patch(Rectangle((44.5 - 4.5, 15.5), 9.0, 3.0, facecolor="#475569", edgecolor="black", lw=0.8, alpha=0.92))
    # Rail Y bore at Y=44.5, seat at X=22.5
    ax3.add_patch(Rectangle((14.5, 44.5 - 2.5), 8.0, 5.0, facecolor="#1e293b", edgecolor="black", lw=0.8, alpha=0.9))
    ax3.add_patch(Rectangle((22.5, 44.5 - 4.75), 2.75, 9.5, facecolor="#1e293b", edgecolor="black", lw=0.8, alpha=0.9))
    ax3.add_patch(Rectangle((15.5, 44.5 - 4.5), 3.0, 9.0, facecolor="#475569", edgecolor="black", lw=0.8, alpha=0.92))

    # Symmetric margin annotations (green arrows matching user's sketch!)
    ax3.annotate("", xy=(55.0, 20.5), xytext=(49.5, 26.0),
                 arrowprops=dict(arrowstyle="<->", color="#16a34a", lw=2.0))
    ax3.text(53.0, 25.5, "7.8 mm", fontsize=7.5, fontweight="bold", color="#15803d")
    ax3.annotate("", xy=(20.5, 55.0), xytext=(26.0, 49.5),
                 arrowprops=dict(arrowstyle="<->", color="#16a34a", lw=2.0))
    ax3.text(23.5, 53.5, "7.8 mm", fontsize=7.5, fontweight="bold", color="#15803d")
    ax3.annotate("", xy=(39.5, 35.5), xytext=(35.5, 39.5),
                 arrowprops=dict(arrowstyle="<->", color="#16a34a", lw=2.0))
    ax3.text(39.0, 39.5, "5.7 mm\nbridge", fontsize=7.3, fontweight="bold", color="#15803d")
    ax3.text(35.0, 49.0, "Identical on ALL 6 bores:\n• D = 44.5 mm\n• 2.50 mm seat\n• 8.00 mm cbore depth\n• 5.50 mm M5×8 engage",
             fontsize=7.2, fontweight="bold", color="#0f172a",
             bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#24809e", alpha=0.94))

    ax3.set_xlim(0, 60)
    ax3.set_ylim(0, 60)
    ax3.set_aspect("equal")
    ax3.grid(True, linestyle=":", alpha=0.35)
    ax3.set_xlabel("X (mm)", fontsize=7.5)
    ax3.set_ylabel("Y (mm)", fontsize=7.5)
    ax3.tick_params(labelsize=6.5)
    ax3.set_title("Symmetric Z = 10 mm Cross-Section\n(Both Holes Identical Depth & Balanced Margins)", fontsize=8.8, fontweight="bold", pad=5)

    fig.suptitle(
        "R067 Internal 3-Way Corner: Same 55 mm Shape · Fixed Balanced Symmetry & Identical Bore Depths",
        fontsize=11.0, fontweight="bold", y=0.98
    )
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(str(OUT_PNG), dpi=160)
    print(f"Saved {OUT_PNG}")


if __name__ == "__main__":
    main()
