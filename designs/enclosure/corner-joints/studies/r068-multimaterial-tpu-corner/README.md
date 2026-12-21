# R068: Support-free multi-material PETG + 95A TPU 3-way 2020 corner & standalone coupon

Snapmaker U1 multi-toolhead counterpart to [R067](../r067-uniform-3way-corner/README.md),
verified directly against the official **80/20 `20-2020`** extrusion and
**80/20 `75-3581`** (`M5 × 8.00 mm` BHSCS + `3.00 mm` slide-in economy T-nut)
STEP models in [references/8020-cots/](../../../references/8020-cots/provenance.json).

![R068 support-free multi-material overview and cross-section](../../../docs/images/r068-multimaterial-tpu-corner.png)

## Engineering architecture

1. **100% support-free open exterior-wrap (zero roof overhangs):**
   Three symmetric `5.50 mm` structural wings (`4.50 mm` solid PETG core +
   `1.00 mm` 95A TPU damping pad) with `45°` triangular stiffening webs, `R8` /
   `R3.5` fillets, and `R1.5` outer spine rounds. Prints flat on `Z = 0` with
   supports **OFF**: zero horizontal roofs over rail cavities, zero floating
   bridges, and `1.38 mm` max TPU bridge span (truncated teardrop bore tops).
2. **Full 3-way $S_3$ symmetry & zero deep tunnels:**
   All six M5 fastener ports sit identically at `38.0 mm` from the rail datum
   (exact midpoint of the `20–56 mm` arm: `18.0 mm` from the stop face and
   `18.0 mm` from the arm tip) with shallow `2.80 mm` flush exterior
   counterbores (`Ø10.0 mm`, `45°` truncated teardrop crowns on vertical walls)
   for unobstructed straight-on hex-driver access from outside the cube.
3. **Self-squaring `500.0 mm` clear interior:**
   Solid `20 × 20 × 20 mm` corner stop block fused across three full `400 mm²`
   faces into the `4.50 mm` PETG structural walls, with `45°` self-supporting
   tapered `Ø3.90 mm` PETG nibs registering into the `Ø4.19 mm` 80/20 center
   bores.
4. **True 3D PETG + 95A TPU mechanical interlocks:**
   Because PETG and TPU have weak flat-face chemical adhesion, every TPU zone
   is physically locked into PETG:
   - **Embedded T-channel anchor rails** (`1.2 mm` neck → `2.4 mm` head, `2.2 mm`
     deep inside the `4.50 mm` PETG walls) along both edges of all six `1.00 mm`
     rail damping pads.
   - **Stepped captive TPU thread-grip collars** (`Ø4.70 mm` ID gripping M5×0.8
     threads to hold pre-loaded `75-3581` T-nuts snug at the slide-on gap;
     `Ø7.70 mm` flared retention ring trapped physically under solid PETG).
   - **Recessed `1.80 mm` 95A TPU corner foot / bumper** wrapping the exterior
     `R1.5` corner apex, locked into the solid `20³` PETG block with `3.2 mm`
     T-bars.
   - **Six `45°`-beveled `4.86 × 1.10 × 10.0 mm` TPU slot-alignment ribs**
     (`23–33 mm`) indexing the `5.26 mm` 80/20 slot mouth (`0.20 mm/side`
     clearance).
   - **Snapmaker Orca Beam Interlocking ON** (`interlocking_beam = 1`),
     supports **OFF**, prime tower **ON**, ooze prevention **ON**.
5. **Purpose-built standalone test coupon (not a chopped corner):**
   Clean, symmetric, support-free `61.5 × 25.5 × 25.5 mm` single-rail L-bracket
   (`19.30 cm³` PETG + `3.56 cm³` TPU) testing both horizontal and vertical
   flanges, the `Ø3.90 mm` center-bore nib, T-channel interlocks, captive
   `Ø4.70 mm` T-nut pre-tensioning collars, and `45°` slot ribs.

## CAD verification (official 80/20 STEP models)

- **Shared reference module:** [designs/enclosure/shared/hardware_8020.py](../../../shared/hardware_8020.py)
- **Full corner (`61.5 × 61.5 × 61.5 mm`):** `37.48 cm³` PETG + `10.16 cm³`
  95A TPU (`47.64 cm³` total); `0.000 mm³` PETG/TPU overlap; watertight manifold
  solids.
- **Standalone coupon (`61.5 × 25.5 × 25.5 mm`):** `19.30 cm³` PETG + `3.56 cm³`
  95A TPU (`22.85 cm³` total).
- **Mating interference:** `0.000 mm³` against all three real 80/20 `20-2020`
  rails and all six real 80/20 `75-3581` T-nuts (`2.83 mm` min T-nut gap,
  `0.84 mm` screw-tip clearance above the `6.34 mm` slot floor, clear `Ø12 mm`
  straight driver corridors).
- **Automated overhang audit (passed):** `Corner_TPU` and `Coupon_TPU` have
  `0` air overhangs (`0.00 mm²`!). Circular `Ø4.70 mm` TPU thread-grip bores
  give identical `4.34 mm³` thread engagement across all 6 screws.

## Snapmaker U1 print workflow

Both `.3mf` projects are pre-configured for **`Snapmaker U1 (0.4 nozzle)`**
(`0.20 mm` layers, `4` wall loops, `30%` gyroid, **supports OFF**, **Beam
Interlocking ON**, `70 °C` Textured PEI bed) aligned to loaded slots:
- **Slot 3:** Yellow 95A TPU (`#F4C032`) → `R068_*_TPU95A`
- **Slot 4:** Green PETG (`#2D9E59`) → `R068_*_PETG`

1. Print [r068-enclosure-test-coupon-multimaterial.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-test-coupon-multimaterial.3mf) first (`22.85 cm³` total).
2. Test pre-loading two `80/20 75-3581` M5×8 + economy T-nuts into the TPU
   collars, sliding a real `80/20 20-2020` rail onto the coupon until it seats
   on the stop block & nib, and tightening to torque.
3. Physical fit, multi-material bond strength, and clamped stiffness remain
   **untested** until you print and bench-check the test coupon.

## Files

- Source: [build.py](build.py) · verification figure script: [render_overview.py](render_overview.py)
- Promoted exports (`designs/enclosure/exports/`):
  - **Combined Snapmaker U1 plate (Inner R067 + Outer R068):** [r068-enclosure-corners-plate-u1.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-corners-plate-u1.3mf) ([plate preview](../../../docs/images/r068-u1-corners-plate.png))
  - Standalone test coupon: [r068-enclosure-test-coupon-multimaterial.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-test-coupon-multimaterial.3mf) · [PETG STL](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-test-coupon-petg.stl) · [TPU STL](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-test-coupon-tpu.stl)
  - Full 3-way corner: [r068-enclosure-corner-multimaterial.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-corner-multimaterial.3mf) · [PETG STL](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-corner-petg.stl) · [TPU STL](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-corner-tpu.stl) · [FCStd](../../../../../../archive/enclosure/superseded-corner-exports/r068-enclosure-corner-multimaterial.FCStd)
