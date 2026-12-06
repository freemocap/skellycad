# Capture Enclosure — Build and Assembly Guide

## Scope

The enclosure project is an active set of modular hardware families built
around 500 mm lengths of 2020 T-slotted aluminum extrusion [@8020Inc2020]. No
complete enclosure assembly has been selected as production-qualified yet; use
the part-family exports in `exports/` for print-fit bench trials.

## Active candidate hardware

- **Rail saddle (R061):** Hinged 2020-rail saddle arm and swing jaw in
  `standard` and `compact` drop configurations
  ([rail-saddle/studies/r061-wide-arm-pair/](../rail-saddle/studies/r061-wide-arm-pair/README.md)).
- **Corner cap (R066):** 3 mm wall corner cap for 2020 frame junctions
  ([corner-joints/studies/r066-3mm-corner-cap/](../corner-joints/studies/r066-3mm-corner-cap/)).

## Print settings

- **Material:** PETG recommended for hinge compliance and rail clamping creep resistance.
- **Nozzle / layers:** 0.4 mm nozzle, 0.2 mm layer height, 4 perimeters, ≥25% gyroid infill.
- **Units:** Millimeters at 100% scale.

## Assembly notes

1. Print one trial set of `r061-enclosure-rail-saddle-standard-arm.stl` and `r061-enclosure-rail-saddle-standard-jaw.stl` (or compact pair) and test-fit the hinge pin and 2020 rail clamping fit.
2. Print one `r066-enclosure-corner-cap.stl` trial piece and verify fastener access and rail seating against 2020 stock before printing a full set of eight corners.
3. For load-bearing cantilever revisions, follow the worked FEA methodology in [rail-saddle/studies/r028-wide-saddle/README.md](../rail-saddle/studies/r028-wide-saddle/README.md) using `tools/cad/solid_load_case.py`.

## Validation status

- **Geometry & FEA comparisons:** Passed on individual study candidates (see per-study READMEs).
- **Physical fit & structural bench test:** Untested; required before promoting any family candidate to a selected assembly.
