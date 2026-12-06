# Gearbox Zoo — Print and Break-In Guide (R001)

## Overview

A single 162 × 162 mm print-in-place demo tray (plus four standalone modules)
built in FreeCAD 1.1.4 comparing four 3D-printable robotics reduction
mechanisms side by side: Herringbone Planetary (4:1), Wolfrom Split-Ring (36:1),
Cycloidal Drive (-10:1), and Strain-Wave / Harmonic (-20:1).

## Print settings (FDM, 0.4 mm nozzle)

- **Material:** PETG preferred (PLA works for Bays 1–3, but Bay 4's flexspline benefits from PETG compliance).
- **Layer height / walls:** 0.2 mm layer height, 3–4 perimeters, 15–20% infill.
- **Elephant's-foot control:** Disable first-layer over-extrusion or add `0.15 mm` elephant's-foot compensation so print-in-place clearances do not fuse at Z = 0.
- **Built-in clearances:** `0.22 mm` tooth flank backlash, `0.35 mm` radial print-in-place gap, `0.40 mm` vertical Z gap.
- **Supports:** None required.

## Post-print inspection and break-in

1. Allow the build plate to cool completely before lifting the tray.
2. Gently rock each central input knob back and forth to free minor seam tacks.
3. For Bay 2 (Wolfrom 36:1), lift the puck out of its tray pocket to inspect the stacked upper/lower rings.

## Validation status

- **Geometry:** Passed (watertight STLs and FreeCAD `.FCStd` ZIP/XML verified).
- **Physical print-in-place fit:** Untested; pending first FDM print trial.

## Rebuilding from source

Run `src/build.py` with the pinned FreeCAD Python and `src/preview.py` with the
CAD tooling Python.
