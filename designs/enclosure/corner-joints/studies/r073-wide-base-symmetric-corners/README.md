# R073 — Wide-Base 3-Fold Symmetric Bead-and-Groove Corners (PETG + 95A TPU)

Candidate multi-material inner + outer 3-way corner pair updating **R072** from
physical Snapmaker U1 print feedback (R072's outer piece tipped over on its
`94 mm²` base).

![R073 wide-base 3-fold symmetric corners overview](../../../docs/images/r073-wide-base-symmetric-corners.png)

## Physical print fix from R072

- **7× larger flat bed-contact base on `R073_Outer`:** Beveled the `(-1, -1, -1)`
  outer corner apex all the way up to `a_bed = +7.00 mm` (`x + y + z = +12.12 mm`),
  stopping `1.52 mm` below the interior TPU rail-pad corners and `4.55 mm` below
  the `(20, 0, 0)` rail corners.
  - Direct flat bed contact area increased from `94 mm²` → **`661.2 mm²`**
    (`507.3 mm²` solid PETG perimeter ring + `153.9 mm²` centered T-locked
    `Ø14.0 mm` 95A TPU non-slip corner bumper pad), a **`39.2 mm`** wide
    equilateral triangular stance.
  - Total print height dropped by `10 mm` to **`35.3 mm`** (wider base than
    height, matching `R073_Inner`'s `31.8 mm` height), paired with a `6 mm`
    outer brim in the Snapmaker U1 `.3mf`.
- **Retains all R072 $C_{3v}$ symmetric engineering & DFM features:**
  `0.00 mm²` TPU overhang on both bodies, un-chopped 4-lug T-profile + center-pin
  80/20 `20-2020` end plugs, `3.40 mm` / `3.20 mm` deep TPU T-slot keys,
  smooth pill-tapered `40°` bead-and-groove edge snaps along vertical mating
  walls (`0.55 mm` = `21%` elastic TPU flex), unbroken outer skin, filleted
  inner pyramid ribs, and `0.000 mm³` interference against all 3 official 80/20
  STEP rails and all 12 `75-3581` fasteners.

## Promoted exports

- **Combined Snapmaker U1 `.3mf` plate:** [r073-enclosure-wide-base-corners-u1.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r073-enclosure-wide-base-corners-u1.3mf)
  - Globally unique sub-object IDs (`1, 2, 3, 4` → `10, 20`), Slot 3 Yellow 95A TPU
    (`#F4C032`), Slot 4 Green PETG (`#2D9E59`), `enable_support=0`,
    `brim_type=outer_only` (`6 mm`), `interlocking_beam=1`, `enable_prime_tower=1`,
    `ooze_prevention=1`, bed `70 °C`.
- **Native FreeCAD parts file:** [r073-enclosure-wide-base-corners.FCStd](../../../../../../archive/enclosure/superseded-corner-exports/r073-enclosure-wide-base-corners.FCStd)
- **Individual STLs:** [outer PETG](../../../../../../archive/enclosure/superseded-corner-exports/r073-enclosure-outer-petg.stl) · [outer TPU](../../../../../../archive/enclosure/superseded-corner-exports/r073-enclosure-outer-tpu.stl) · [inner PETG](../../../../../../archive/enclosure/superseded-corner-exports/r073-enclosure-inner-petg.stl) · [inner TPU](../../../../../../archive/enclosure/superseded-corner-exports/r073-enclosure-inner-tpu.stl)

## Verification summary

| Check | Result |
| --- | --- |
| Flat bed-contact area (`Z < 0.05 mm`) | Outer **`661.2 mm²`** (`507.3` PETG + `153.9` TPU; `39.2 mm` wide vs `35.3 mm` tall), Inner **`1,060.9 mm²`** (**passed**) |
| Official `80/20 20-2020` STEP rail & 12× `75-3581` fastener interference | `0.000 mm³` (**passed**) |
| Diagonal `(+1,+1,+1)` snap trajectory (`gap = 0..40 mm`) vs rails & Outer PETG | `0.000 mm³` (**passed**) |
| Mesh overhang audit (`> 55°` from vertical) | Outer TPU **`0.00 mm²`**, Inner TPU **`0.00 mm²`**, Inner PETG `3.18 mm²`, Outer PETG `44.31 mm²` |
| **Physical print stability, fit & snap feel on Snapmaker U1** | **Untested** (pending physical print) |
