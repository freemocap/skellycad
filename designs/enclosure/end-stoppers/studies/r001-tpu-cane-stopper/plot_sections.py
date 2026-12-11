"""Render annotated 2D cross-section engineering plots from exported FreeCAD slices."""
from __future__ import annotations

import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

ROOT = Path(__file__).resolve().parents[5]
OUT = ROOT / "generated" / "enclosure" / "r001-tpu-cane-stopper"


def _fill_rings(ax, rings: list[list[list[float]]], facecolor: str, edgecolor: str, lw: float = 1.2, alpha: float = 0.85, zorder: int = 2):
    """Plot closed 2D section polygons using area-sorted outer/hole painting."""
    if not rings:
        return
    def poly_area(pts):
        a = 0.0
        for i in range(len(pts) - 1):
            a += pts[i][0] * pts[i + 1][1] - pts[i + 1][0] * pts[i][1]
        return abs(a) * 0.5

    sorted_rings = sorted(rings, key=poly_area, reverse=True)
    # Largest ring is outer wall; smaller enclosed rings are holes
    outer = sorted_rings[0]
    ax.add_patch(Polygon(outer, closed=True, facecolor=facecolor, edgecolor=edgecolor, linewidth=lw, alpha=alpha, zorder=zorder))
    for inner in sorted_rings[1:]:
        ax.add_patch(Polygon(inner, closed=True, facecolor="white", edgecolor=edgecolor, linewidth=lw, alpha=1.0, zorder=zorder + 0.2))


def main() -> None:
    data = json.loads((OUT / "sections.json").read_text(encoding="utf-8"))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 6.4), dpi=180)
    fig.patch.set_facecolor("white")

    # Panel A: Horizontal cross-section at Z = 25 mm
    _fill_rings(ax1, data["z25_stopper"], facecolor="#2b7a8c", edgecolor="#163f4a", lw=1.3, alpha=0.82, zorder=2)
    _fill_rings(ax1, data["z25_rail"], facecolor="#c8d0d8", edgecolor="#3a424a", lw=1.2, alpha=0.92, zorder=4)

    ax1.set_aspect("equal")
    ax1.set_xlim(-22, 22)
    ax1.set_ylim(-21, 23)
    ax1.set_xlabel("X (mm)", fontsize=10)
    ax1.set_ylabel("Y (mm)", fontsize=10)
    ax1.set_title("Horizontal Section at Z = 25 mm (Socket & Retention Fit)", fontsize=11.5, fontweight="bold", pad=10)
    ax1.grid(True, linestyle=":", alpha=0.35, zorder=0)

    # Dimension callouts on Panel A
    ax1.annotate("4.1 mm flat wall\n(3.3 mm min corner)", xy=(12.2, 6.0), xytext=(13.5, 16.5),
                 fontsize=8.5, ha="center",
                 arrowprops=dict(arrowstyle="->", color="#163f4a", lw=1.0),
                 bbox=dict(boxstyle="round,pad=0.25", fc="#eef7f9", ec="#2b7a8c", lw=0.8))
    ax1.annotate("Grip beads (8x)\n0.20 mm/side TPU\ncompression", xy=(9.9, -6.2), xytext=(14.0, -16.5),
                 fontsize=8.5, ha="center",
                 arrowprops=dict(arrowstyle="->", color="#b22222", lw=1.1),
                 bbox=dict(boxstyle="round,pad=0.25", fc="#fff3f3", ec="#b22222", lw=0.8))
    ax1.annotate("Corner relief flute\n(0.5 mm+ sharp-burr clearance)", xy=(-10.0, 10.0), xytext=(-13.2, 18.2),
                 fontsize=8.5, ha="center",
                 arrowprops=dict(arrowstyle="->", color="#163f4a", lw=1.0),
                 bbox=dict(boxstyle="round,pad=0.25", fc="#eef7f9", ec="#2b7a8c", lw=0.8))
    ax1.annotate("T-slot rib (4x)\n4.90 -> 5.36 mm taper\n4.2 mm air vent behind", xy=(-8.2, 0.0), xytext=(-14.5, -15.5),
                 fontsize=8.5, ha="center",
                 arrowprops=dict(arrowstyle="->", color="#163f4a", lw=1.0),
                 bbox=dict(boxstyle="round,pad=0.25", fc="#eef7f9", ec="#2b7a8c", lw=0.8))
    ax1.text(0, 0, "20-2020\nAl rail", ha="center", va="center", fontsize=8, fontweight="bold", color="#222a30", zorder=6)

    # Panel B: Vertical cross-section at Y = 0 mm
    for ring in data["y0_stopper"]:
        ax2.add_patch(Polygon(ring, closed=True, facecolor="#2b7a8c", edgecolor="#163f4a", lw=1.3, alpha=0.85, zorder=2))
    # Show full 20 mm outer envelope of the seated rail behind the Y=0 mid-plane T-slot cut
    ax2.add_patch(Polygon([[-10, 12], [10, 12], [10, 62], [-10, 62]], closed=True,
                          facecolor="#e5eaef", edgecolor="#7a848e", lw=0.9, linestyle="--", alpha=0.55, zorder=1.5))
    for ring in data["y0_rail"]:
        ax2.add_patch(Polygon(ring, closed=True, facecolor="#c4cdd6", edgecolor="#3a424a", lw=1.2, alpha=0.95, zorder=4))

    ax2.set_aspect("equal")
    ax2.set_xlim(-34, 34)
    ax2.set_ylim(-7, 62)
    ax2.set_xlabel("X (mm)", fontsize=10)
    ax2.set_ylabel("Z height from print bed (mm)", fontsize=10)
    ax2.set_title("Vertical Mid-Plane Section (Y = 0 mm, Seated 2020 Rail)", fontsize=11.5, fontweight="bold", pad=10)
    ax2.grid(True, linestyle=":", alpha=0.35, zorder=0)

    # Vertical dimension lines with generous margins
    ax2.annotate("", xy=(21.0, 0), xytext=(21.0, 44), arrowprops=dict(arrowstyle="<->", color="#163f4a", lw=1.2))
    ax2.text(22.2, 22, "44.0 mm\n(1.73 in)\ntotal", va="center", ha="left", fontsize=8.5, fontweight="bold", color="#163f4a")

    ax2.annotate("", xy=(-21.0, 0), xytext=(-21.0, 12), arrowprops=dict(arrowstyle="<->", color="#8b4513", lw=1.2))
    ax2.text(-22.2, 6, "12.0 mm\ncushion\nbase", va="center", ha="right", fontsize=8.3, color="#8b4513", fontweight="bold")

    ax2.annotate("", xy=(-21.0, 12), xytext=(-21.0, 44), arrowprops=dict(arrowstyle="<->", color="#163f4a", lw=1.2))
    ax2.text(-22.2, 28, "32.0 mm\nsocket\n(1.26 in)", va="center", ha="right", fontsize=8.3, color="#163f4a")

    ax2.annotate("", xy=(-17, -2.5), xytext=(17, -2.5), arrowprops=dict(arrowstyle="<->", color="#163f4a", lw=1.1))
    ax2.text(0, -3.5, "34.0 mm flared bumper foot (0.6 mm waffle tread)", ha="center", va="top", fontsize=8.3, color="#163f4a")

    ax2.annotate("2.0 mm entry funnel\n+ 3.0 mm rib lead-in", xy=(10.8, 43.0), xytext=(21.5, 54.0),
                 fontsize=8.3, ha="center",
                 arrowprops=dict(arrowstyle="->", color="#163f4a", lw=1.0),
                 bbox=dict(boxstyle="round,pad=0.25", fc="#eef7f9", ec="#2b7a8c", lw=0.8))
    ax2.annotate("80/20 Inc. 20-2020\n(dashed = 20 mm envelope;\nsolid = Y=0 core section)", xy=(-3.6, 52.0), xytext=(-20.5, 53.5),
                 fontsize=8.0, ha="center",
                 arrowprops=dict(arrowstyle="->", color="#3a424a", lw=1.0),
                 bbox=dict(boxstyle="round,pad=0.25", fc="#f4f6f8", ec="#66707a", lw=0.8))

    fig.suptitle("R001 TPU Cane-Tip End Stopper for 2020 Extrusion — Computed CAD Cross-Sections (mm)",
                 fontsize=13, fontweight="bold", y=0.98)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(OUT / "dimensions-schematic.png", dpi=180)
    plt.close(fig)
    print("Wrote", OUT / "dimensions-schematic.png")


if __name__ == "__main__":
    main()
