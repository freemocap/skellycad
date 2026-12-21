# R070 — Cutout-Lip-Clip Multi-Material 80/20 20-2020 Corners (PETG + 95A TPU)

Candidate multi-material inner + outer 3-way corner system that preserves the
sleek **R068 open triangular cutout silhouette** with **100% solid unbroken
exterior faces** (nothing punches through the outside) while adding a **flush
outer cutout lip** on the inner corner that nests directly into the cutout and
clips into a **blind 95A TPU-cushioned edge pocket**.

![R070 cutout-lip-clip multi-material corners overview](../../../docs/images/r070-cutout-lip-clip-corners.png)

## Key changes from R069

1. **Restored sleek `R068` open cutout shape + 100% unbroken outer skin:**
   Outer corner returns to `WEB_START = 44.0 mm` (`x + y = 64.0 mm` triangular
   cutout between the arms) and eliminates all through-holes on the exterior faces
   (`>= 1.15 mm` solid continuous PETG outer skin everywhere).
2. **Flush inner-corner outer cutout lip + hidden blind cutout-edge clip:**
   - `R070_Inner` adds three sleek outer triangular lips (`x >= 20.5, y >= 20.5,
     64.65 <= x + y <= 75.0, z in [-4.95, 0]`) that drop directly into `R070_Outer`'s
     open cutouts to close the void cleanly and sit flush with the exterior.
   - Centered along each lip's inner diagonal edge, a compact blind notched PETG
     snap tongue (`5.80 mm` stem, `7.00 mm` barb, `0°` vertical overhang on the
     print bed) slides along `(-1, -1, -1)` into a **blind 95A TPU-lined edge
     pocket** (`6.10 mm` throat → `7.35 mm` catch) recessed into `R070_Outer`'s
     cutout edge. Tangential `±w` detent ribs stay invariant along `(-1, -1, -1)`
     (`dw = 0`), flexing 95A TPU by `0.45 mm/side` (`5.803 mm³` mid-snap flex)
     before clicking cleanly into the blind catch with `0.000 mm³` PETG collision.
3. **Retains all verified 80/20 `20-2020` & multi-material TPU upgrades:**
   - Form-fitting 4-lug T-profile + `Ø3.88 × 5.20 mm` center-pin 80/20 rail-end plugs.
   - Deeper `3.50 mm` (outer) & `3.20 mm` (inner, diagonal-beveled) 95A TPU T-slot keys.
   - Sleek `5.20 mm` outer wall with `1.75 mm` (`33.7%`) continuous TPU (`31.31 cm³`
     PETG + `14.03 cm³` TPU = `30.9%` TPU) and flush `75-3581` M5×8 BHSCS heads.
   - Continuous `1.50 mm` 95A TPU rail coating (`37.28 cm³` PETG + `7.77 cm³` TPU =
     `17.3%` TPU) + T-anchors + captive `Ø4.70 mm` TPU grip collars on `R070_Inner`.

## Promoted exports

- **Combined Snapmaker U1 `.3mf` plate:** [r070-enclosure-cutout-lip-corners-u1.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r070-enclosure-cutout-lip-corners-u1.3mf)
  - Globally unique sub-object IDs (`1, 2, 3, 4` → `10, 20`), Slot 3 Yellow 95A TPU
    (`#F4C032`), Slot 4 Green PETG (`#2D9E59`), `enable_support=0`,
    `interlocking_beam=1`, `enable_prime_tower=1`, `ooze_prevention=1`, bed `70 °C`.
- **Native FreeCAD parts file:** [r070-enclosure-cutout-lip-corners.FCStd](../../../../../../archive/enclosure/superseded-corner-exports/r070-enclosure-cutout-lip-corners.FCStd)
- **Individual STLs:** [outer PETG](../../../../../../archive/enclosure/superseded-corner-exports/r070-enclosure-outer-petg.stl) · [outer TPU](../../../../../../archive/enclosure/superseded-corner-exports/r070-enclosure-outer-tpu.stl) · [inner PETG](../../../../../../archive/enclosure/superseded-corner-exports/r070-enclosure-inner-petg.stl) · [inner TPU](../../../../../../archive/enclosure/superseded-corner-exports/r070-enclosure-inner-tpu.stl)

## Verification summary

| Check | Result |
| --- | --- |
| Official `80/20 20-2020` STEP rail interference (3 rails × 4 bodies) | `0.000 mm³` (**passed**) |
| Diagonal `(+1,+1,+1)` snap-insertion trajectory (`gap = 0..40 mm`) vs rails & Outer PETG | `0.000 mm³` (**passed**) |
| Outer exterior skin unbroken (zero through-holes) | Verified solid (`>= 1.15 mm` skin, **passed**) |
| Mid-snap blind TPU detent flex | `5.803 mm³` (**passed**, seated clear) |
| All 12 official `80/20 75-3581` M5×8 screws & economy T-nuts | `0.000 mm³` collision (**passed**) |
| Mesh overhang audit (`> 55°`, non-bore) | Inner PETG `0.00 mm²`, Inner TPU `0.00 mm²`, Outer TPU `4.64 mm²` (**support-free**) |
| **Physical print fit & blind clip feel on Snapmaker U1** | **Untested** (pending physical print) |
