# R072 — 3-Fold Symmetric Bead-and-Groove Multi-Material 80/20 20-2020 Corners (PETG + 95A TPU)

Candidate multi-material inner + outer 3-way corner pair re-engineered with
**true $C_{3v}$ 3-fold symmetry on both parts** so both print along the
`(1, 1, 1)` assembly axis with **`0.00 mm²` TPU overhang**, un-chopped 80/20
4-lug T-profile end plugs, true-circular chamfered M5 counterbores, filleted
industrial-design edges, and a smooth pill-tapered `40°` **bead-and-groove edge
snap** running along vertical (`0°` overhang) mating walls.

![R072 3-fold symmetric bead-and-groove corners overview](../../../docs/images/r072-symmetric-bead-groove-corners.png)

## Engineering & DFM improvements over R071

1. **True $C_{3v}$ 3-fold symmetric print orientation on BOTH parts (`0.00 mm²` TPU overhang):**
   - `R072_Outer` sits flat on a **flush architectural beveled corner apex**
     (`x + y + z = -5.20 mm`, recessed T-locked `Ø8.4 mm` 95A TPU bumper core,
     zero protruding step/notch; paired with a `5 mm` outer brim in the U1 `.3mf`).
   - All three exterior wings rise at **`35.3°`** from vertical (`< 45°`), all
     three 4-lug T-profile 80/20 end plugs and all six `3.40 mm` deep boat-tapered
     TPU T-slot keys point **UPWARD at `+35.3°`** (eliminating every butchered
     horizontal overhang chop), and all six M5 counterbores are true circles at
     `35.3°` with `0.6 mm` entry chamfers (zero teardrop distortion, zero flat bridges).
2. **Smooth pill-tapered `40°` bead-and-groove edge snap along vertical mating walls:**
   - Outer cutout mating walls lie strictly parallel to the `(1, 1, 1)` assembly
     axis (`0°` vertical on both print beds), leaving `1.22 mm` of solid unbroken
     green PETG exterior skin (`x + y = 57.0 mm` on outside face).
   - Each outer edge carries a `2.60 mm` thick T-anchored 95A TPU cushion sculpted
     with a **4-station lofted pill-tapered `40°` concave divot** (`23 mm` span,
     `0.75 mm` deep — zero chopped block ends, **`0.00 mm²` overhang > 45°**).
   - Each inner flush chamfered outer lip carries a matching **lofted pill-tapered
     `40°` PETG bead** (`21 mm` span, `0.80 mm` proud). During snap-in along
     `(-1, -1, -1)`, the bead elastically compresses the 95A TPU cushion by
     **`0.55 mm` (`21%` elastomer compression)** with zero PETG cantilever bending
     and rests in the divot with `0.20 mm` clearance (`0.000 mm³` PETG collision).
3. **Industrial-design finishing across both parts:**
   - Smooth `R2.0 mm` exterior corner spines, `R3.0 mm` outer wing tips, `0.6 mm`
     chamfered counterbore entries, `R2.2 mm` filleted inner pyramid ribs,
     `0.65 mm` perimeter-chamfered inner cutout lips, and cleanly inset `19.0 mm`
     inner 95A TPU rail pads (`0.50 mm` clear of the 80/20 `R1.5` rail corners —
     zero blocky TPU spillover).

## Promoted exports

- **Combined Snapmaker U1 `.3mf` plate:** [r072-enclosure-symmetric-corners-u1.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r072-enclosure-symmetric-corners-u1.3mf)
  - Globally unique sub-object IDs (`1, 2, 3, 4` → `10, 20`), Slot 3 Yellow 95A TPU
    (`#F4C032`), Slot 4 Green PETG (`#2D9E59`), `enable_support=0`,
    `brim_type=outer_only` (`5 mm`), `interlocking_beam=1`, `enable_prime_tower=1`,
    `ooze_prevention=1`, bed `70 °C`.
- **Native FreeCAD parts file:** [r072-enclosure-symmetric-corners.FCStd](../../../../../../archive/enclosure/superseded-corner-exports/r072-enclosure-symmetric-corners.FCStd)
- **Individual STLs:** [outer PETG](../../../../../../archive/enclosure/superseded-corner-exports/r072-enclosure-outer-petg.stl) · [outer TPU](../../../../../../archive/enclosure/superseded-corner-exports/r072-enclosure-outer-tpu.stl) · [inner PETG](../../../../../../archive/enclosure/superseded-corner-exports/r072-enclosure-inner-petg.stl) · [inner TPU](../../../../../../archive/enclosure/superseded-corner-exports/r072-enclosure-inner-tpu.stl)

## Verification summary

| Check | Result |
| --- | --- |
| Official `80/20 20-2020` STEP rail interference (3 rails × 4 bodies) | `0.000 mm³` (**passed**) |
| Diagonal `(+1,+1,+1)` snap trajectory (`gap = 0..40 mm`) vs rails & Outer PETG | `0.000 mm³` (**passed**) |
| Mid-snap continuous bead elastic TPU flex (`0.55 mm` = `21%`) | `32.046 mm³` (**passed**, seated clear) |
| All 12 official `80/20 75-3581` M5×8 screws & economy T-nuts | `0.000 mm³` collision (**passed**) |
| Mesh overhang audit (`> 55°` from vertical) | Outer TPU **`0.00 mm²`**, Inner TPU **`0.00 mm²`**, Inner PETG **`3.18 mm²`**, Outer PETG **`44.31 mm²`** (circular bore tangents only) |
| **Physical print fit, brim release & snap feel on Snapmaker U1** | **Untested** (pending physical print) |
