# Gearbox Zoo — 4-in-1 Print-in-Place Sampler

A single 162 × 162 mm print-in-place demo tray (plus 4 standalone modules) built in FreeCAD 1.1.4 to compare four common 3D-printable robotics reduction mechanisms side by side.

## Included Mechanisms

| Bay | Mechanism | Ratio | Geometry | Key Takeaway |
| :--- | :--- | :---: | :--- | :--- |
| **1 (Top-Left)** | **Herringbone Planetary** | `4:1` | `Zs=9, Zp=9, Zr=27`, `m=2.0 mm`, `±20°` helix | Self-centering double-helical teeth; high efficiency, backdrivable, moderate ratio per stage. |
| **2 (Top-Right)** | **Wolfrom Split-Ring** | `36:1` | Bottom `Z9/Z27 (m=2.0)` + Top `Z8/Z27 (m=36/19)` | Massive reduction in one flat pancake; outer coral sleeve creeps at 1/36× input speed. Lift puck out of tray pocket to inspect the stacked rings. |
| **3 (Bottom-Left)** | **Cycloidal Drive** | `-10:1` | `N=11` fixed pins, 10-lobe disk, `e=1.5 mm`, 4 output pins | High shock resistance and low backlash; eccentric cam wobbles the disk while the 4-pin carrier extracts pure slow reverse rotation. |
| **4 (Bottom-Right)** | **Strain-Wave / Harmonic** | `-20:1` | `Zc=42` fixed circular spline, `Zf=40` flexspline (`m=1.25 mm`) | Elliptical wave generator engages teeth at 0°/180° and clears at 90°/270°; zero-backlash in principle, flex-fatigue sensitive in rigid plastics. |

## Files

- **Editable parametric builder:** [src/build.py](src/build.py)
- **Preview renderer:** [src/preview.py](src/preview.py)
- **Native FreeCAD assembly:** `generated/gearbox-zoo/r001/gearbox-zoo.FCStd`
- **Combined print-in-place STL:** `generated/gearbox-zoo/r001/gearbox-zoo-all-in-one.stl`
- **Individual printable STLs:** `01-herringbone-planetary-4to1.stl`, `02-wolfrom-split-ring-36to1.stl`, `03-cycloidal-drive-10to1.stl`, `04-strain-wave-harmonic-20to1.stl`

## Print Notes (FDM, 0.4 mm Nozzle)

- **Material:** PETG or PLA (PETG preferred for Bay 4 flexspline compliance).
- **Clearances built in:** `0.22 mm` tooth flank backlash, `0.35 mm` radial print-in-place gap, `0.40 mm` vertical Z gap.
- **Slicer tips:** `0.2 mm` layer height, 3–4 perimeters, **disable** elephant's-foot over-extrusion (or add `0.15 mm` elephant's-foot compensation), no supports needed.
- **Validation status:** Geometry verified watertight and `.FCStd` ZIP/XML verified; physical print-in-place fit trial pending.
