"""Render a visual verification preview of the combined Snapmaker U1 inner+outer corners plate."""
from pathlib import Path
import numpy as np
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[5]
OUT_DIR = ROOT / "generated/enclosure/r068-multimaterial-tpu-corner"
OUT_PNG = OUT_DIR / "r068-u1-corners-plate.png"


def main():
    inner = trimesh.load(str(OUT_DIR / "r067-inner-print-oriented.stl"), force="mesh")
    outer_petg = trimesh.load(str(OUT_DIR / "r068-corner-petg.stl"), force="mesh")
    outer_tpu = trimesh.load(str(OUT_DIR / "r068-corner-tpu.stl"), force="mesh")

    # Place at exact 3MF plate coordinates (88, 135, 0) and (184, 135, 0)
    inner.apply_translation([88.0 - 0.5 * (inner.bounds[0][0] + inner.bounds[1][0]),
                             135.0 - 0.5 * (inner.bounds[0][1] + inner.bounds[1][1]),
                             -inner.bounds[0][2]])
    ocx = 0.5 * (min(outer_petg.bounds[0][0], outer_tpu.bounds[0][0]) + max(outer_petg.bounds[1][0], outer_tpu.bounds[1][0]))
    ocy = 0.5 * (min(outer_petg.bounds[0][1], outer_tpu.bounds[0][1]) + max(outer_petg.bounds[1][1], outer_tpu.bounds[1][1]))
    oz0 = min(outer_petg.bounds[0][2], outer_tpu.bounds[0][2])
    outer_petg.apply_translation([184.0 - ocx, 135.0 - ocy, -oz0])
    outer_tpu.apply_translation([184.0 - ocx, 135.0 - ocy, -oz0])

    fig = plt.figure(figsize=(11.5, 5.2), dpi=160)
    fig.patch.set_facecolor("white")

    light = np.array([0.38, 0.52, 0.76])
    light /= np.linalg.norm(light)
    all_verts, all_fc = [], []
    for mesh, color in ((inner, "#2D9E59"), (outer_petg, "#2D9E59"), (outer_tpu, "#F4C032")):
        verts = mesh.vertices[mesh.faces]
        normals = mesh.face_normals
        intensity = np.clip(0.32 + 0.68 * np.abs(normals @ light), 0.25, 1.0)
        base_rgb = np.array(matplotlib.colors.to_rgb(color))
        all_verts.append(verts)
        all_fc.append(np.clip(base_rgb[None, :] * intensity[:, None], 0, 1))
    cat_v = np.concatenate(all_verts, axis=0)
    cat_fc = np.concatenate(all_fc, axis=0)

    for idx, (elev, azim, subtitle) in enumerate([
        (28, -58, "Isometric Plate View (270 × 270 mm Snapmaker U1 Bed)"),
        (82, -90, "Top-Down Spacing Check (27.7 mm Clearance)"),
    ], start=1):
        ax = fig.add_subplot(1, 2, idx, projection="3d")
        # Draw Textured PEI build plate outline
        bed = np.array([[[0, 0, 0], [270, 0, 0], [270, 270, 0], [0, 270, 0]]])
        ax.add_collection3d(Poly3DCollection(bed, facecolors=(0.16, 0.18, 0.20, 0.14), edgecolors="#334155", linewidths=1.2))
        ax.add_collection3d(Poly3DCollection(cat_v, facecolors=cat_fc, linewidths=0.02, edgecolors=(0.08, 0.12, 0.10, 0.10)))
        ax.set_xlim(0, 270)
        ax.set_ylim(0, 270)
        ax.set_zlim(0, 110)
        ax.set_box_aspect([270, 270, 110])
        ax.view_init(elev=elev, azim=azim)
        ax.set_xlabel("X (mm)", fontsize=8)
        ax.set_ylabel("Y (mm)", fontsize=8)
        ax.set_zlabel("Z (mm)", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.set_title(subtitle, fontsize=9.5, fontweight="bold", pad=4)

    handles = [
        Patch(facecolor="#2D9E59", edgecolor="#14532d", label="Slot 4: Green PETG — R067 Inner Corner (left, flat on 1,061 mm² triangle) + R068 Outer Core (right)"),
        Patch(facecolor="#F4C032", edgecolor="#a16207", label="Slot 3: Yellow 95A TPU — R068 Outer Damping Pads, Captive Ø4.7 Collars, 45° Ribs & Foot"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=1, fontsize=8.2, frameon=True, bbox_to_anchor=(0.5, 0.01))
    fig.suptitle(
        "Snapmaker U1 Single-Plate .3mf: Inner (R067) + Outer (R068) 80/20 Corners · Support-Free · Beam Interlocking ON",
        fontsize=11.0, fontweight="bold", y=0.98
    )
    fig.tight_layout(rect=[0, 0.11, 1, 0.93])
    fig.savefig(str(OUT_PNG), dpi=160)
    print(f"Saved {OUT_PNG}")


if __name__ == "__main__":
    main()
