"""Render R006 native 55 x 55 mm views, deeper arch + baby PLA support pins cross-section, and .3mf plate."""

from __future__ import annotations

import math
import struct
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZipFile

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Polygon, Rectangle
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
GEN_DIR = ROOT / "generated" / "notebook-corner-stay"

COLORS = {
    "PETG": "#2D9E59",   # Slot 4 Green PETG HF
    "TPU":  "#F4C032",   # Slot 3 Yellow TPU 95A
    "PLA":  "#E72F1D",   # Slot 1 Red PLA (stronger 0.48 mm spacer + baby support pins)
}


def load_binary_stl(path: Path) -> np.ndarray:
    data = path.read_bytes()
    n_tris = struct.unpack("<I", data[80:84])[0]
    tris = np.empty((n_tris, 3, 3), dtype=np.float32)
    off = 84
    for i in range(n_tris):
        vals = struct.unpack_from("<12fH", data, off)
        tris[i, 0] = vals[3:6]
        tris[i, 1] = vals[6:9]
        tris[i, 2] = vals[9:12]
        off += 50
    return tris


def _subdivide_large_tris(tris: np.ndarray, max_edge: float = 4.5) -> np.ndarray:
    cur = tris
    for _ in range(4):
        e0 = np.linalg.norm(cur[:, 1] - cur[:, 0], axis=1)
        e1 = np.linalg.norm(cur[:, 2] - cur[:, 1], axis=1)
        e2 = np.linalg.norm(cur[:, 0] - cur[:, 2], axis=1)
        big = np.maximum(np.maximum(e0, e1), e2) > max_edge
        if not np.any(big):
            break
        keep = cur[~big]
        b = cur[big]
        m01 = 0.5 * (b[:, 0] + b[:, 1])
        m12 = 0.5 * (b[:, 1] + b[:, 2])
        m20 = 0.5 * (b[:, 2] + b[:, 0])
        t1 = np.stack([b[:, 0], m01, m20], axis=1)
        t2 = np.stack([m01, b[:, 1], m12], axis=1)
        t3 = np.stack([m20, m12, b[:, 2]], axis=1)
        t4 = np.stack([m01, m12, m20], axis=1)
        cur = np.concatenate([keep, t1, t2, t3, t4], axis=0)
    return cur


def _shade_faces(tris: np.ndarray, hex_color: str, light_dir: np.ndarray) -> np.ndarray:
    rgb = np.array([int(hex_color[i:i+2], 16) / 255.0 for i in (1, 3, 5)], dtype=np.float32)
    v1 = tris[:, 1] - tris[:, 0]
    v2 = tris[:, 2] - tris[:, 0]
    n = np.cross(v1, v2)
    norm = np.linalg.norm(n, axis=1, keepdims=True)
    n = np.divide(n, np.maximum(norm, 1e-9))
    ld = light_dir / np.linalg.norm(light_dir)
    diff = np.clip(np.abs(n @ ld), 0.0, 1.0)
    shade = 0.50 + 0.50 * diff
    rgba = np.ones((len(tris), 4), dtype=np.float32)
    rgba[:, :3] = np.clip(rgb[None, :] * shade[:, None], 0.0, 1.0)
    return rgba


def plot_combined_3d(ax, meshes: dict[str, np.ndarray], elev: float, azim: float, title: str):
    all_tris = []
    all_colors = []
    light = np.array([0.45, -0.35, 0.82], dtype=np.float32)
    if elev < 0:
        light = np.array([0.35, 0.35, -0.85], dtype=np.float32)
    for mat, tris in meshes.items():
        sub = _subdivide_large_tris(tris, max_edge=4.0)
        all_tris.append(sub)
        all_colors.append(_shade_faces(sub, COLORS[mat], light))

    combined_tris = np.concatenate(all_tris, axis=0)
    combined_rgba = np.concatenate(all_colors, axis=0)

    poly = Poly3DCollection(combined_tris, facecolors=combined_rgba, edgecolors="none", antialiased=False)
    ax.add_collection3d(poly)

    pts = combined_tris.reshape(-1, 3)
    xmin, ymin, zmin = pts.min(axis=0)
    xmax, ymax, zmax = pts.max(axis=0)
    span_x = xmax - xmin
    span_y = ymax - ymin
    cx, cy = 0.5 * (xmin + xmax), 0.5 * (ymin + ymax)
    ax.set_xlim(cx - 0.53 * span_x, cx + 0.53 * span_x)
    ax.set_ylim(cy - 0.65 * span_y, cy + 0.65 * span_y)
    ax.set_zlim(-2.0, 12.0)
    ax.set_box_aspect((2.6, 0.85, 0.35))
    ax.view_init(elev=elev, azim=azim)
    ax.set_title(title, fontsize=10.5, fontweight="bold", pad=6)
    ax.set_xlabel("X (mm)", fontsize=8)
    ax.set_ylabel("Y (mm)", fontsize=8)
    ax.set_zlabel("Z (mm)", fontsize=8)
    ax.tick_params(labelsize=7)


def plot_diagonal_cross_section(ax):
    """Cross-section along x = y showing the deeper 6 mm inner arch, 0.48 mm PLA spacer, and baby support pins."""
    s2 = math.sqrt(2.0)

    def u_apex(xy_in: float) -> float:
        r_a = max(1.2, 3.2 - 0.35 * xy_in)
        return (xy_in + r_a * (1.0 - 1.0 / s2)) * s2

    def u_mouth(mouth_rec: float) -> float:
        scallop = max(0.3, 1.8 * (1.0 - 0.04 * mouth_rec))
        return 55.0 / s2 - mouth_rec - scallop

    u_p0 = u_apex(0.0)
    u_p1 = u_apex(1.20)
    u_t112 = u_apex(2.20)
    u_t160 = u_apex(3.40)
    u_t192 = u_apex(5.20)
    u_t224 = u_apex(8.50)

    u_riv_c = 2.10 * s2
    u_f0, u_f1 = u_riv_c - 1.15, u_riv_c + 1.15
    u_n0, u_n1 = u_riv_c - 0.68, u_riv_c + 0.68

    u_seam_in = (3.20 + 1.60 * (1.0 - 1.0 / s2)) * s2
    u_arch_1 = (4.60 + 2.00 * (1.0 - 1.0 / s2)) * s2
    u_arch_2 = (6.60 + 2.50 * (1.0 - 1.0 / s2)) * s2
    u_arch_c = (9.20 + 3.20 * (1.0 - 1.0 / s2)) * s2
    u_pla_in = (3.80 + 1.20 * (1.0 - 1.0 / s2)) * s2

    u_m_petg = u_mouth(0.0)
    u_m_tpu = u_mouth(1.20)
    u_m_sh = u_mouth(2.00)
    u_m_pk = u_mouth(6.20)

    u_tab1 = 55.0 / s2 + 12.0
    u_hc = 55.0 / s2 + 0.55 * 12.0
    u_h0, u_h1 = u_hc - 2.5, u_hc + 2.5

    ax.axhline(2.24, color="#64748B", lw=0.9, ls="--", zorder=1)
    ax.text(53.0, 2.30, "2.24 mm domed crown (34% flatter than R005@250%)", fontsize=7.2, color="#475569", ha="right")

    # 1. PETG base (0.00 .. 0.48 mm)
    ax.add_patch(Polygon([
        (u_p0, 0.0), (u_f0, 0.0), (u_f0, 0.16), (u_n0, 0.16),
        (u_n0, 0.48), (u_p1, 0.48), (u_p0, 0.16),
    ], closed=True, facecolor=COLORS["PETG"], edgecolor="#164E2C", lw=0.9))
    ax.add_patch(Polygon([
        (u_f1, 0.0), (u_m_petg, 0.0), (u_m_petg, 0.48),
        (u_n1, 0.48), (u_n1, 0.16), (u_f1, 0.16),
    ], closed=True, facecolor=COLORS["PETG"], edgecolor="#164E2C", lw=0.9))

    # 2. TPU deeper arched vault roof + captive rivet
    ax.add_patch(Polygon([
        (u_f0, 0.0), (u_f1, 0.0), (u_f1, 0.16), (u_n1, 0.16),
        (u_n1, 0.48), (u_seam_in, 0.48), (u_seam_in, 1.12),
        (u_arch_1, 1.28), (u_arch_2, 1.44), (u_arch_c, 1.60),
        (u_m_tpu, 1.60), (u_m_sh, 1.92), (u_m_pk, 2.24),
        (u_t224, 2.24), (u_t192, 1.92), (u_t160, 1.60),
        (u_t112, 1.12), (u_p1, 0.48),
        (u_n0, 0.48), (u_n0, 0.16), (u_f0, 0.16),
    ], closed=True, facecolor=COLORS["TPU"], edgecolor="#8A6808", lw=0.9))

    # 3. Stronger 0.48 mm grounded PLA spacer + flush pull-tab
    ax.add_patch(Polygon([
        (u_pla_in, 0.48), (u_m_petg, 0.48), (u_m_petg, 0.0),
        (u_h0, 0.0), (u_h0, 0.96), (u_pla_in, 0.96),
    ], closed=True, facecolor=COLORS["PLA"], edgecolor="#7E160D", lw=0.9, alpha=0.88))
    ax.add_patch(Polygon([
        (u_h1, 0.0), (u_tab1, 0.0), (u_tab1, 0.96), (u_h1, 0.96),
    ], closed=True, facecolor=COLORS["PLA"], edgecolor="#7E160D", lw=0.9, alpha=0.88))

    # Baby PLA support pins along x = y: center vault pin at (16.5, 16.5) -> u = 23.33,
    # and center mouth-edge pin at u ≈ u_m_tpu - 1.2
    for u_pin in (16.5 * s2, u_m_tpu - 1.2):
        ax.add_patch(Polygon([
            (u_pin - 0.90, 0.96), (u_pin + 0.90, 0.96),
            (u_pin + 0.40, 1.44), (u_pin - 0.40, 1.44),
        ], closed=True, facecolor=COLORS["PLA"], edgecolor="#7E160D", lw=0.9))

    for z in (0.16, 0.48, 0.96, 1.12, 1.44, 1.60, 1.92):
        ax.axhline(z, color="#94A3B8", lw=0.35, ls=":", alpha=0.55)

    ax.annotate("Deep 6 mm inner\narch curve", xy=(u_arch_2, 1.44), xytext=(7.2, 2.65),
                fontsize=7.3, ha="center", arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("0.64 mm (4-layer) TPU\ndomed roof", xy=(20.0, 2.24), xytext=(20.5, 2.70),
                fontsize=7.3, ha="center", arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("Baby PLA pins (Ø0.8 tip)\n0.16 mm breakaway gap", xy=(u_m_tpu - 1.2, 1.44), xytext=(37.5, 2.65),
                fontsize=7.3, ha="center", arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("Stronger 0.48 mm (3-layer)\ngrounded PLA spacer", xy=(16.0, 0.72), xytext=(17.0, -0.58),
                fontsize=7.3, ha="center", arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.annotate("Zero-float flush\n0.96 mm pull-tab", xy=(u_m_petg + 2.0, 0.48), xytext=(41.5, -0.58),
                fontsize=7.3, ha="center", arrowprops=dict(arrowstyle="->", lw=0.8))

    ax.axhline(0.0, color="#0F172A", lw=1.2)
    ax.set_xlim(0.0, 54.0)
    ax.set_ylim(-0.85, 3.05)
    ax.set_title("C. Cross-Section (x = y, Native 55 mm, Deeper Arch + Baby PLA Pins)", fontsize=10.2, fontweight="bold", pad=6)
    ax.set_xlabel("Diagonal distance from outer apex u (mm)", fontsize=8.5)
    ax.set_ylabel("Height Z (mm)", fontsize=8.5)
    ax.tick_params(labelsize=8)
    ax.grid(axis="x", alpha=0.25)


def plot_3mf_plate(ax, threemf_path: Path):
    ns = {
        "m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02",
        "p": "http://schemas.microsoft.com/3dmanufacturing/production/2015/06",
    }
    ext_color = {"4": COLORS["PETG"], "3": COLORS["TPU"], "1": COLORS["PLA"]}

    with ZipFile(threemf_path, "r") as zf:
        ms_root = ET.fromstring(zf.read("Metadata/model_settings.config"))
        part_ext = {
            p.attrib["id"]: p.find("./metadata[@key='extruder']").attrib["value"]
            for p in ms_root.findall(".//part")
        }
        main_root = ET.fromstring(zf.read("3D/3dmodel.model"))

        parent_parts: dict[str, list[tuple[str, str]]] = {}
        for obj in main_root.findall("./m:resources/m:object", ns):
            comps = [
                (c.attrib["{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path"].lstrip("/"),
                 c.attrib["objectid"])
                for c in obj.findall("./m:components/m:component", ns)
            ]
            parent_parts[obj.attrib["id"]] = comps

        ax.add_patch(Rectangle((0.5, 1.0), 270, 270, facecolor="#F5F7FA", edgecolor="#334155", lw=1.5))
        # Highlight default Snapmaker Orca prime tower zone at (13, 214.5)
        ax.add_patch(Rectangle((13, 214.5), 35, 35, facecolor="#E2E8F0", edgecolor="#64748B", lw=1.0, ls="--"))
        ax.text(30.5, 232, "Prime\nTower", fontsize=7, ha="center", va="center", color="#475569")
        ax.plot([135.5, 135.5], [1, 271], color="#CBD5E1", lw=0.7, ls="--")
        ax.plot([0.5, 270.5], [136, 136], color="#CBD5E1", lw=0.7, ls="--")

        count = 0
        labels = ["Front Cover (252 mm)", "Back Cover (252 mm)"]
        for item in main_root.findall("./m:build/m:item", ns):
            oid = item.attrib["objectid"]
            tx = [float(x) for x in item.attrib["transform"].split()]
            dx, dy = tx[9], tx[10]
            for sub_path, sub_id in parent_parts[oid]:
                sub_root = ET.fromstring(zf.read(sub_path))
                sub_obj = sub_root.find(f".//m:object[@id='{sub_id}']", ns)
                verts = np.array([
                    [float(v.attrib["x"]) + dx, float(v.attrib["y"]) + dy]
                    for v in sub_obj.findall(".//m:vertex", ns)
                ])
                tris = np.array([
                    [int(t.attrib["v1"]), int(t.attrib["v2"]), int(t.attrib["v3"])]
                    for t in sub_obj.findall(".//m:triangle", ns)
                ])
                col = ext_color.get(part_ext[sub_id], "#888888")
                zorder = {"4": 2, "1": 3, "3": 4}.get(part_ext[sub_id], 1)
                ax.triplot(verts[:, 0], verts[:, 1], tris, color=col, lw=0.18, alpha=0.78, zorder=zorder)
            ax.text(dx, dy - 35, labels[count] if count < len(labels) else f"#{count+1}",
                    fontsize=8.2, fontweight="bold", ha="center", color="#0F172A", zorder=10)
            count += 1

    ax.set_xlim(-5, 276)
    ax.set_ylim(-5, 276)
    ax.set_aspect("equal")
    ax.set_title(f"D. Direct .3mf Plate Parse ({count}× Connected 259.4 mm Bars on U1)", fontsize=10.2, fontweight="bold", pad=6)
    ax.set_xlabel("Bed X (mm)", fontsize=8.5)
    ax.set_ylabel("Bed Y (mm)", fontsize=8.5)
    ax.tick_params(labelsize=8)


def main() -> int:
    meshes = {
        "PETG": load_binary_stl(GEN_DIR / "notebook-corner-stay-petg.stl"),
        "TPU":  load_binary_stl(GEN_DIR / "notebook-corner-stay-tpu.stl"),
        "PLA":  load_binary_stl(GEN_DIR / "notebook-corner-stay-pla-release.stl"),
    }

    fig = plt.figure(figsize=(14, 10.2), dpi=170)
    fig.patch.set_facecolor("white")

    ax1 = fig.add_subplot(2, 2, 1, projection="3d")
    plot_combined_3d(ax1, meshes, elev=34, azim=-72, title="A. Connected 252 mm Edge Bar (Top View)")

    ax2 = fig.add_subplot(2, 2, 2, projection="3d")
    plot_combined_3d(ax2, meshes, elev=-34, azim=-108, title="B. Underside View (14 Flush TPU Rivets + 0.48 mm Ribbon)")

    ax3 = fig.add_subplot(2, 2, 3)
    plot_diagonal_cross_section(ax3)

    ax4 = fig.add_subplot(2, 2, 4)
    plot_3mf_plate(ax4, GEN_DIR / "notebook-corner-stay-252mm-pair-u1.3mf")

    legend_handles = [
        Patch(facecolor=COLORS["PETG"], edgecolor="#164E2C", label="Slot 4: Green PETG HF (0.48 mm base + 10 mm connecting ribbon)"),
        Patch(facecolor=COLORS["TPU"],  edgecolor="#8A6808", label="Slot 3: Yellow TPU 95A (deep 6 mm arch + 4-layer roof + 14 rivets)"),
        Patch(facecolor=COLORS["PLA"],  edgecolor="#7E160D", label="Slot 1: Red PLA (0.48 mm spacers + 20 baby Ø0.8 mm pins)"),
    ]
    fig.legend(handles=legend_handles, loc="lower center", ncol=3, fontsize=8.2, frameon=True, bbox_to_anchor=(0.5, 0.01))
    fig.suptitle("Kokuyo Campus Semi-B5 (252 mm) Connected Corner Stay Pair (R007) — Snapmaker U1",
                 fontsize=13, fontweight="bold", y=0.98)
    plt.tight_layout(rect=(0.0, 0.05, 1.0, 0.95))

    out_png = GEN_DIR / "audit-overview.png"
    fig.savefig(out_png, dpi=170)
    plt.close(fig)
    print(f"Saved {out_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
