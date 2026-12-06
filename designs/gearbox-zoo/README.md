# Gearbox Zoo — 4-in-1 Print-in-Place Sampler

A 162 × 162 mm print-in-place demo tray (plus four standalone modules) comparing
four common 3D-printable robotics reduction mechanisms side by side.

![Gearbox Zoo 4-in-1 overview](docs/images/hero.png)

## Status

- **Selected complete assembly:** None (pending physical print-in-place trial)
- **Current review candidate:** **R001**
- **Validation:** Geometry and native `.FCStd` checks **passed**; physical print-in-place fit **untested**

## Included mechanisms

| Bay | Mechanism | Ratio | Geometry | Key takeaway |
| --- | --- | :---: | --- | --- |
| **1 (Top-Left)** | **Herringbone Planetary** | `4:1` | `Zs=9, Zp=9, Zr=27`, `m=2.0 mm`, `±20°` helix | Self-centering double-helical teeth; high efficiency, backdrivable. |
| **2 (Top-Right)** | **Wolfrom Split-Ring** | `36:1` | Bottom `Z9/Z27 (m=2.0)` + Top `Z8/Z27 (m=36/19)` | High reduction in one flat pancake; outer sleeve creeps at 1/36× input speed. |
| **3 (Bottom-Left)** | **Cycloidal Drive** | `-10:1` | `N=11` fixed pins, 10-lobe disk, `e=1.5 mm`, 4 output pins | High shock resistance and low backlash via eccentric wobble + pin carrier. |
| **4 (Bottom-Right)** | **Strain-Wave / Harmonic** | `-20:1` | `Zc=42` circular spline, `Zf=40` flexspline (`m=1.25 mm`) | Elliptical wave generator engages teeth at 0°/180°; compliance-sensitive in rigid plastics. |

## Quick links

- **Editable parametric source:** [src/build.py](src/build.py) · [src/preview.py](src/preview.py)
- **Manufacturing & native exports (R001):** [exports/](exports/) (`gearbox-zoo.FCStd`, `gearbox-zoo-all-in-one.stl`, and 4 standalone STLs)
- **Detail views:** [docs/images/details.png](docs/images/details.png)
- **Bill of Materials:** [BOM.csv](BOM.csv)
- **Print & break-in guide:** [docs/assembly.md](docs/assembly.md)

## Licensing

Hardware designs and exports are licensed under `CERN-OHL-S-2.0`, scripts under
`AGPL-3.0-or-later`, and documentation under `CC-BY-SA-4.0`
(see root [LICENSE](../../LICENSE)). No proprietary or COTS components are required.
