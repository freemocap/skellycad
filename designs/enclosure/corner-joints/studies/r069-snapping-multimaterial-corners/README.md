# R069 — Form-Fitting Snap-Together Multi-Material 80/20 20-2020 Corners (PETG + 95A TPU)

Candidate multi-material inner + outer 3-way corner system built directly against
the official **80/20 Inc. `20-2020`** extrusion STEP and **`75-3581`** M5×8 BHSCS +
slide-in economy T-nut STEP, incorporating physical Snapmaker U1 print feedback
from R067/R068.

![R069 snapping multi-material corners overview](../../../docs/images/r069-snapping-multimaterial-corners.png)

![R069 official 80/20 20-2020 and 75-3581 fit cross-sections](../../../docs/images/r069-rail-section-detail.png)

## Design changes from R067/R068

1. **Form-fitting 80/20 `20-2020` rail-end plugs on the `20×20×20 mm` stop block:**
   Replaces the small R068 nubs with a tapered `Ø3.88 → Ø2.60 × 5.20 mm` center bore
   pin plus **four sculpted T-profile slot-cavity lugs** (`4.66 mm` mouth neck,
   `7.40 mm` T-cavity flare, `5.50 mm` axial engagement) matching the exact 80/20
   internal cavity profile. Horizontal lug undersides are beveled at `45°` for
   support-free printing.
2. **Deeper form-fitting 95A TPU T-slot alignment keys (`3.50 mm` outer / `3.20 mm` inner):**
   More than 3× deeper than R068's `1.10 mm` keys, extending past the `1.50 mm` 80/20
   lip deep into the `6.34 mm` T-slot cavity:
   - **Outer corner:** `10.0 mm` long × `3.50 mm` deep keys placed at `43.8..53.8 mm`
     (maximum lever arm near wing tips, clear of both the `20..25.5 mm` end plug and
     `33.5..42.5 mm` T-nut).
   - **Inner corner:** `12.0 mm` long × `3.20 mm` deep keys placed at `26.5..38.5 mm`
     with a `45°` leading-edge bevel parallel to the `(+1, +1, +1)` diagonal assembly
     axis so they clear the `5.26 mm` 80/20 slot lips along the entire snap path and
     print at `0°` vertical overhang.
3. **Thinner global outer wall + thicker TPU damping proportion:**
   - Outer wall reduced from `5.50 mm` → **`5.20 mm`** while increasing the
     continuous 95A TPU rail-contact layer by 75% from `1.00 mm` → **`1.75 mm`**
     (`33.7%` of wall thickness; `29.8%` of total outer volume: `34.62 cm³` PETG +
     `14.66 cm³` 95A TPU).
   - Uniform `2.80 mm` uncompressed seat (`1.05 mm` PETG + `1.75 mm` TPU → `~2.45 mm`
     clamped) keeps all six `75-3581` M5×8 BHSCS heads (`2.75 mm` tall) flush with the
     exterior faces when tightened while leaving `0.79 mm` clearance to the `6.34 mm`
     80/20 slot floor.
4. **Multi-material inner corner (`R069_Inner`):**
   Preserves the balanced `55 × 55 × 55 mm` symmetric pyramid (`D = 44.5 mm`,
   `7.8 | 5.7 | 7.8 mm` diagonal margins) and adds a continuous **`1.50 mm` 95A TPU**
   coating on all six rail-contact faces (`33.70 cm³` PETG + `7.80 cm³` TPU = `18.8%`
   TPU), T-channel mechanical interlock bars, captive `Ø4.70 mm` TPU thread-grip
   collars, and the six `3.20 mm` deep TPU T-slot keys. Together with `R069_Outer`,
   all four faces of every rail are isolated in 95A TPU.
5. **Flush snap-together inner ↔ outer mating interface:**
   - Outer corner's three green triangular webs extend flush to `u + v = 75 mm`
     (matching `R069_Inner` edge-to-edge with zero step/void), with `1.15 mm` recessed
     triangular registration pockets swept along `(+1, +1, +1)` and stepped
     TPU-cushioned snap detent slots (`6.30 mm` throat → `7.50 mm` catch recess).
   - Inner corner adds matching `1.00 mm` raised triangular registration bosses and
     three notched PETG snap-clip fins (`6.10 mm` stem, `7.20 mm` barb) protruding
     straight along `(-1, -1, -1)` (`0°` vertical overhang on the print bed). During
     snap engagement the barb flexes the `1.50 mm` 95A TPU throat by `0.45 mm/side`
     (`6.066 mm³` mid-snap TPU flex at `gap = 2.0 mm`) before seating cleanly inside
     the catch recess with `0.000 mm³` PETG-to-PETG interference.

## Promoted exports

- **Combined Snapmaker U1 `.3mf` plate:** [r069-enclosure-snapping-corners-u1.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r069-enclosure-snapping-corners-u1.3mf)
  - Both `R069_Inner` (`Z = 0.000..31.8 mm`, flat on its `1,061 mm²` central triangle)
    and `R069_Outer` (`Z = 0.000..59.8 mm`, flat on its bottom wing) on the
    `270 × 270 mm` Textured PEI plate with globally unique sub-object IDs (`1, 2, 3, 4` → `10, 20`).
  - Pre-mapped to Snapmaker U1 slots: Slot 1 Red PLA, Slot 2 Black PLA,
    **Slot 3 Yellow 95A TPU (`#F4C032`)**, **Slot 4 Green PETG (`#2D9E59`)**;
    `enable_support=0`, `interlocking_beam=1`, `enable_prime_tower=1`,
    `ooze_prevention=1`, bed `70 °C` on Slots 3–4.
- **Native FreeCAD parts file:** [r069-enclosure-snapping-corners.FCStd](../../../../../../archive/enclosure/superseded-corner-exports/r069-enclosure-snapping-corners.FCStd)
- **Individual STLs:** [outer PETG](../../../../../../archive/enclosure/superseded-corner-exports/r069-enclosure-outer-petg.stl) · [outer TPU](../../../../../../archive/enclosure/superseded-corner-exports/r069-enclosure-outer-tpu.stl) · [inner PETG](../../../../../../archive/enclosure/superseded-corner-exports/r069-enclosure-inner-petg.stl) · [inner TPU](../../../../../../archive/enclosure/superseded-corner-exports/r069-enclosure-inner-tpu.stl)

## Verification summary

| Check | Result |
| --- | --- |
| Official `80/20 20-2020` STEP rail interference (3 rails × 4 bodies) | `0.000 mm³` (**passed**) |
| Diagonal `(+1,+1,+1)` snap-insertion trajectory (`gap = 0..40 mm`) vs rails & Outer PETG | `0.000 mm³` (**passed**) |
| Mid-snap TPU detent barb flex (`gap = 2.0 mm`) | `6.066 mm³` (**passed**, seated clear) |
| All 12 official `80/20 75-3581` M5×8 screws & economy T-nuts | `0.000 mm³` collision (**passed**) |
| Mesh overhang audit (`> 55°` from vertical, non-bore) | Inner PETG `0.00 mm²`, Inner TPU `0.00 mm²`, Outer TPU `5.32 mm²` (**support-free**) |
| STL solidity & `.3mf` global object-ID uniqueness | All 4 STLs watertight; IDs `1,2,3,4,10,20` unique (**passed**) |
| **Physical print fit & snap-retention feel on Snapmaker U1** | **Untested** (pending physical print) |

## Rebuilding

```powershell
.cad-tools\FreeCAD_1.1.4-Windows-x86_64-py311\bin\python.exe designs\enclosure\corner-joints\studies\r069-snapping-multimaterial-corners\build.py
tools\cad\.venv\Scripts\python.exe designs\enclosure\corner-joints\studies\r069-snapping-multimaterial-corners\render.py
```
