# Printed Skull Display Stands — Build and Assembly Guide (R008)

## Overview

R008 provides matching two-piece display stands for printed mouse and rat skulls
with connected jaws. Each stand lifts the lowest skull point to 75 mm above the
table and uses underside U.S. nickel pockets for ballast [@usmintNickelSpecifications].

## Print settings

- **Units:** Millimeters at 100% scale.
- **Suggested material:** PETG or PLA, 0.4 mm nozzle, 0.2 mm layer height, 3–4 perimeters.
- **Orientation:**
  - Print `mouse-base.stl`, `rat-base.stl`, and `nickel-pocket-cap.stl` flat on their undersides.
  - `mouse-stem.stl` and `rat-stem.stl` are pre-oriented on their side with the captured nut slot facing upward and teardrop screw-passage crowns oriented print-up.
- **Supports:** Inspect the curved underside and cradle in your slicer; local supports may be needed depending on overhang performance.
- **Caution:** The native `.FCStd` files include reference skull meshes for visual inspection. Export or slice only the stand STL files in `exports/`.

## Assembly steps

1. Clear any stringing from the 4 mm deep base pocket and the side-loading nut slot in the stem foot.
2. Insert one DIN 934 M2.5 hex nut (5 mm across flats, 2 mm thick) into the stem's side nut slot before seating the stem [@westfieldM25Nut].
3. Seat the lower stem foot 4 mm into the matching base pocket (0.25 mm nominal clearance per side).
4. Drive one M2.5 × 12 mm socket head cap screw vertically upward through the base underside into the captured nut until snug [@westfieldSocketCapDimensions].
5. Stack two U.S. nickels into each underside pocket (4 nickels / 20 g nominal for mouse; 8 nickels / 40 g nominal for rat).
6. Test-fit and bond each `nickel-pocket-cap.stl` into its 1.2 mm cap seat (clearance-fit glue-in cap; not a validated snap fit).
7. Rest the printed skull gently on the lift-off cradle (0.18 mm nominal clearance; no clips or adhesive).

## Validation status

- **Geometry and native files:** Passed. Watertight, consistently wound meshes; clearance checks and FreeCAD ZIP/XML reopen checks passed.
- **Physical fit and strength:** Untested. Slicing, print tolerances, glue-in cap retention, and physical joint strength require a print trial before accepting R008 as a selected release.

## Rebuilding from source

Run `src/build.py`, `src/check_contacts.py`, and `src/preview.py` with the CAD
tooling Python, and `src/native.py` with the pinned FreeCAD Python
(see [docs/development.md](../../../docs/development.md)).
