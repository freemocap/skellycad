# R067: Balanced symmetric internal 3-way 6-screw 2020 corner bracket

Drop-in `55.0 × 55.0 × 55.0 mm` parametric replacement for the legacy internal
3-way corner bracket (`corner-3way-6screw.stl`), verified directly against the
official **80/20 `20-2020`** extrusion and **80/20 `75-3581`** (`M5 × 8.00 mm`
BHSCS + `3.00 mm` slide-in economy T-nut) STEP models in
[references/8020-cots/](../../../references/8020-cots/provenance.json).

![R067 legacy vs balanced symmetric corner comparison](../../../docs/images/r067-uniform-3way-corner.png)

## What was fixed (keeping the exact 55 mm internal shape)

1. **Balanced 3-way $S_3$ hole symmetry on every 45° bevel face:**
   The legacy corner placed holes asymmetrically at `35 mm` and `44 mm`,
   leaving a `28.3 mm` gap on one side of the diagonal face and a thin `5.4 mm`
   sliver on the other, plus a `17.5 mm` deep blind tunnel. Moving all six
   bores to **`D = 44.5 mm`** (`24.5 mm` from each rail end) makes every
   45° bevel face perfectly mirror-symmetric:
   - **`7.8 mm`** solid outer margin on both ends
   - **`5.7 mm`** solid center bridge between the two `Ø10.0 mm` counterbore mouths
   - **`10.5 mm`** identical gusset depth on all 6 holes
2. **Uniform `M5 × 8 mm` T-nut ports across all 6 bores:**
   Replaces the legacy mixed `10.0 mm / 5.0 mm` bores (`Ø5.625 / Ø11.25 mm`)
   with the enclosure's standard **`2.50 mm` uniform seat**, **`8.00 mm`
   identical shallow counterbore depth**, **`Ø5.50 mm` through-hole**, and
   **`Ø10.00 mm` counterbore**. Every `M5 × 8.00 mm` screw protrudes `5.50 mm`
   into the `6.34 mm` 80/20 slot (full `3.00 mm` T-nut engagement, `0.84 mm`
   clearance above the slot floor).

## CAD verification & validation status

- **Envelope & volume:** `55.0 × 55.0 × 55.0 mm` (flush inside the `540 mm`
  cube), `39.77 cm³`, watertight single-component STL (`8,068` facets),
  verified `.FCStd` ZIP/XML and STEP round-trip.
- **Official 80/20 STEP checks (passed):** `0.000 mm³` interference with all 3
  real `20-2020` rails and all 6 real `75-3581` screws & T-nuts (`2.83 mm` min
  T-nut gap), `100%` full 360° solid `2.50 mm` seats, clear straight `Ø9.5 mm`
  hex-driver corridors on all 6 holes.
- **Physical fit:** Untested; print one trial corner in PETG or PLA+
  (`0.2 mm` layers, `4` perimeters, `25–30%` gyroid) before batch-printing
  eight. For a multi-material PETG + 95A TPU exterior-wrap corner with a
  built-in `20 × 20 × 20 mm` stop block and T-nut pre-tensioning collars, see
  [R068](../r068-multimaterial-tpu-corner/README.md).

## Files

- Source: [build.py](build.py) · comparison script: [render_comparison.py](render_comparison.py)
- Promoted exports:
  - [r067-enclosure-corner-3way-6screw.FCStd](../../../../../../archive/enclosure/superseded-corner-exports/r067-enclosure-corner-3way-6screw.FCStd)
  - [r067-enclosure-corner-3way-6screw.step](../../../../../../archive/enclosure/superseded-corner-exports/r067-enclosure-corner-3way-6screw.step)
  - [r067-enclosure-corner-3way-6screw.stl](../../../../../../archive/enclosure/superseded-corner-exports/r067-enclosure-corner-3way-6screw.stl)
- Release STL: [corner-3way-6screw.stl](../../../../../releases/enclosure/freemocap-camera-cube-enclosure/stls/corner-3way-6screw.stl)
