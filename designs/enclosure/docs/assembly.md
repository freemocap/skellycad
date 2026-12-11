# Capture Enclosure — Build and Assembly Guide

## Scope

The enclosure project is a modular 5-camera capture cube built from **17 uncut
500 mm lengths** of 2020 T-slotted aluminum extrusion [@8020Inc2020] (`500 mm`
clear interior, `540 mm` outer frame cube). For the illustrated interactive 3D
overview, exact BOM quantities, and complete printable STL pack, see the
**[FreeMoCap Camera Cube Enclosure Product Guide](../../../releases/enclosure/freemocap-camera-cube-enclosure/freemocap-camera-cube-enclosure.md)**.
No complete assembly has passed physical batch verification yet; verify print
fit on one corner and one saddle before batch-printing.

## Active candidate hardware

- **Complete 17-rail 5-camera cube pack (`releases/enclosure/freemocap-camera-cube-enclosure/stls/`):**
  3-way 6-screw corners, concept outer corner caps, `R057` sliding midrail
  corners, `R060` crossbar double-T wraps, `R061` standard rail saddle arms and
  hinged jaws (`5×`), `R053` snap-on cold shoes + open-loop rail clips (`3×`),
  and `R054` tight cable clips (`8×`).
- **Rail saddle (R061):** Hinged 2020-rail saddle arm and swing jaw in
  `standard` and optional `compact` drop configurations
  ([rail-saddle/studies/r061-wide-arm-pair/](../rail-saddle/studies/r061-wide-arm-pair/README.md)).
- **Corner cap (R066, optional candidate):** 3 mm wall corner cap for 2020 frame junctions
  ([corner-joints/studies/r066-3mm-corner-cap/](../corner-joints/studies/r066-3mm-corner-cap/)).
- **TPU cane-tip end stopper (R001, optional accessory):** 44 mm slip-on 95A TPU bumper boot and 14 mm fit-check ring for 2020 rail ends
  ([end-stoppers/studies/r001-tpu-cane-stopper/](../end-stoppers/studies/r001-tpu-cane-stopper/README.md)).

## Print settings

- **Material:** PETG recommended for rigid brackets/hinges (creep resistance); **95A (or 90A+) TPU** for the R001 cane-tip end stopper (base-down, no supports, 4 walls, 15–20% gyroid infill).
- **Nozzle / layers:** 0.4 mm nozzle, 0.2 mm layer height, 4 perimeters, ≥25% gyroid infill.
- **Units:** Millimeters at 100% scale.

## Assembly notes

1. Print one trial set of `r061-enclosure-rail-saddle-standard-arm.stl` and `r061-enclosure-rail-saddle-standard-jaw.stl` (or compact pair) and test-fit the hinge pin and 2020 rail clamping fit.
2. Print one `r066-enclosure-corner-cap.stl` trial piece and verify fastener access and rail seating against 2020 stock before printing a full set of eight corners.
3. For TPU rail end stoppers, print `r001-enclosure-tpu-fit-ring.stl` (~10–12 min in 95A TPU) first to verify shove-on friction on your 2020 stock, then print two `r001-enclosure-tpu-end-stopper.stl` boots (one per rail end) base-down without supports.
4. For load-bearing cantilever revisions, follow the worked FEA methodology in [rail-saddle/studies/r028-wide-saddle/README.md](../rail-saddle/studies/r028-wide-saddle/README.md) using `tools/cad/solid_load_case.py`.

## Validation status

- **Geometry & FEA comparisons:** Passed on individual study candidates (see per-study READMEs).
- **Physical fit & structural bench test:** Untested; required before promoting any family candidate to a selected assembly.
