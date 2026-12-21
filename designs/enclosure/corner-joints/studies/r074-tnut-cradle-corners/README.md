# R074 — Compliant TPU T-Nut Standoff & Anti-Rotation Cradle Corners (PETG + 95A TPU)

Candidate multi-material inner + outer 3-way corner pair building on **R073**
(wide `661 mm²` flat base + $C_{3v}$ symmetry + smooth `40°` bead-and-groove
edge snaps) by adding **24 sculpted 95A TPU T-nut standoff & anti-rotation
cradles** (a mirrored pair flanking every one of the 12 M5 fastener ports) for
smooth **pre-load → snap → slide rails → tighten** assembly.

![R074 TPU T-nut standoff and anti-rotation cradles overview](../../../docs/images/r074-tnut-cradle-corners.png)

## New in R074: compliant 95A TPU T-nut helpers on all 12 ports

Each of the 12 M5×8 ports (`6 outer + 6 inner`) now has a mirrored front-and-back
pair of compliant 95A TPU cradles sized strictly inside the official 80/20
`20-2020` `5.26 mm` T-slot mouth (`4.64 mm` wide → `0.31 mm/side` rail
clearance, `0.000 mm³` interference with the aluminum extrusion):

1. **Anti-rotation guide fins (`|x| = 4.65 .. 6.15 mm`, `3.70 mm` tall on outer / `3.30 mm` on inner):**
   Flank the `9.0 × 9.0 × 3.00 mm` official `80/20 75-3581` economy T-nut with
   `0.15 mm` gentle slip clearance, keeping every pre-loaded T-nut aligned dead
   square with the 80/20 T-slot (cannot spin sideways during rail insertion),
   with chamfered outer ski-ramps for smooth rail entry. Both outer and inner
   corners use full-thickness, symmetrical T-slot keys and cradle fins (zero
   angled wedge slices).
2. **Soft compressible standoff pillows (`|x| = 3.05 .. 4.65 mm`, `1.90 mm` tall):**
   Sit directly beneath the outer edges of the pre-loaded T-nut (clearing the
   `Ø5.00 mm` M5 screw shaft by `0.55 mm`), holding the T-nut **`+0.40 mm` proud
   above the `1.50 mm` aluminum rail lip** so the 80/20 rail slides smoothly
   underneath without catching. When the M5×8 bolt is tightened, the flat steel
   T-nut compresses only the soft tapered TPU crown tips (`1.85 mm³` max tip
   flex per fastener) down to `1.50 mm` for solid metal-to-metal clamping
   against the aluminum slot lip.
3. **FDM-compensated M5 bolt bores (physical print feedback fix):**
   Enlarged all 12 ports to account for `0.4 mm`-nozzle angled bore shrinkage:
   `Ø5.80 mm` PETG clearance (`~Ø5.55 mm` printed smooth slip fit), `Ø5.10 mm`
   95A TPU gentle-grip collar (`~Ø4.85 mm` printed finger-push retention, up
   from overly tight `Ø4.70 mm`), and `Ø10.40 mm` counterbore (`~Ø10.15 mm`
   printed for the `Ø9.50 mm` `75-3581` BHSCS head).
4. **Intended assembly sequence:**
   1. Start all 12 M5×8 screws (`80/20 75-3581`) loosely into their captive
      `Ø5.10 mm` TPU grip collars and thread each economy T-nut 2–3 turns so it
      rests squarely inside its TPU cradle on top of the `1.90 mm` standoff
      pillows.
   2. Snap `R074_Inner` and `R074_Outer` together along the diagonal bead-and-groove
      seam.
   3. Slide all three `80/20 20-2020` rails straight into the pre-loaded corner
      until they seat against the 4-lug T-profile end plugs.
   4. Tighten down all 12 M5×8 bolts.

## Promoted exports

- **Combined Snapmaker U1 `.3mf` plate:** [r074-enclosure-tnut-cradle-corners-u1.3mf](../../../exports/r074-enclosure-tnut-cradle-corners-u1.3mf)
  - Globally unique sub-object IDs (`1, 2, 3, 4` → `10, 20`), Slot 3 Yellow 95A TPU
    (`#F4C032`), Slot 4 Green PETG (`#2D9E59`), `enable_support=0`,
    `brim_type=outer_only` (`6 mm`, `0.1 mm` gap), `interlocking_beam=1`,
    `enable_prime_tower=1`, `ooze_prevention=1`, bed `70 °C`. Layer 1 is 100%
    solid PETG on both parts (`Outer TPU Z_min = 1.52 mm`, `Inner TPU Z_min = 0.29 mm`),
    guaranteeing PETG outer brims in Snapmaker Orca.
- **Native FreeCAD parts file:** [r074-enclosure-tnut-cradle-corners.FCStd](../../../exports/r074-enclosure-tnut-cradle-corners.FCStd)
- **Individual STLs:** [outer PETG](../../../exports/r074-enclosure-outer-petg.stl) · [outer TPU](../../../exports/r074-enclosure-outer-tpu.stl) · [inner PETG](../../../exports/r074-enclosure-inner-petg.stl) · [inner TPU](../../../exports/r074-enclosure-inner-tpu.stl)

## Verification summary

| Check | Result |
| --- | --- |
| Official `80/20 20-2020` STEP rail interference (incl. all 24 TPU T-nut cradles) | `0.000 mm³` (**passed**) |
| Pre-loaded `75-3581` T-nuts (`z = 1.92 mm`, `+0.42 mm` above lip) vs rails, PETG & TPU | `0.000 mm³` (**passed**) |
| Clamped `75-3581` T-nuts (`z = 1.50 mm` metal-to-metal) soft standoff tip flex | `1.83 mm³` max/fastener (**passed**) |
| Diagonal `(+1,+1,+1)` snap trajectory (`gap = 0..40 mm`) vs rails & Outer PETG | `0.000 mm³` (**passed**) |
| Flat bed-contact area (`Z < 0.05 mm`) | Outer **`661.2 mm²`** (100% PETG; TPU `Z_min = 1.52 mm`), Inner **`1,060.9 mm²`** (100% PETG; TPU `Z_min = 0.29 mm`) (**passed**) |
| Mesh overhang audit (`> 55°` from vertical) | Outer TPU **`0.00 mm²`**, Inner TPU **`0.00 mm²`**, Inner PETG `3.18 mm²`, Outer PETG `45.98 mm²` |
| **Physical rail slide-in & T-nut cradle feel on Snapmaker U1** | **Untested** (pending physical print) |
