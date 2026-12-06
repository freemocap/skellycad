# ChArUco Board Edge Frame — Build and Assembly Guide (R004)

## Overview

R004 is a physical fit-test kit for edging a 4 mm Coroplast ChArUco calibration
board without obscuring edge-to-edge fiducial graphics. It uses tight
`5.4 × 5.5 mm` flush trim, single-axis corner assembly, stout tapered flute
tongues, and flat 1.4 mm push-through side tacks.

## Print settings

- **Units:** Millimeters at 100% scale.
- **Material:** PETG preferred (PLA acceptable for rigid fit checks).
- **Nozzle / layers:** 0.4 mm nozzle, 0.2 mm layer height, 3 perimeters.
- **Supports:** None required; the `04-slim-side-tack.stl` micro-blade prints 100% flat.

## Fit-test assembly steps

1. Print one set of the R004 test-kit parts in `exports/` (print 2 copies of `04-slim-side-tack.stl`).
2. Test `05-tongue-fit-gauge.stl` inside the open Coroplast flutes to verify friction fit.
3. Slide `01-flute-rail-tight-80mm.stl` onto the fluted edge so the tapered tongues engage cleanly without bulging the printed surface.
4. Seat `02-side-rail-tight-80mm.stl` along the closed side edge and press `04-slim-side-tack.stl` through the rail tack slots into the 3.2 mm Coroplast cavity.
5. Engage `03-corner-cap-tight-48mm.stl` along the single-axis corner joint and inspect corner squareness and flushness.

## Validation status

- **Geometry:** Passed (watertight STLs and valid FreeCAD `.FCStd` assembly).
- **Physical fit:** Untested pending the R004 print trial.

## Rebuilding from source

Run `src/build_r004.py` with the pinned FreeCAD Python and `src/preview_r004.py`
with the CAD tooling Python, or open `open_r004.FCMacro` via `tools/cad/open_in_running.py`.
