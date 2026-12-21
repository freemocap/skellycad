# R075 — One-Piece Compliant Push-On PETG + 95A TPU Mid-Rail Corner & Crossbar Double-T Wrap

Candidate one-piece multi-material upgrades replacing legacy single-material
**R057** (sliding mid-rail corner) and **R060** (one-piece double-T crossbar
wrap) for the 17-rail `80/20 20-2020` `500 mm` capture cube on a **Snapmaker U1**
(`Slot 3 = Yellow 95A TPU`, `Slot 4 = Green PETG`).

![R075 one-piece compliant push-on mid-rail corner and crossbar double-T wrap](../../../docs/images/r075-midrail-crossbar.png)

## Compliant push-on 95A TPU design (all 12 ports & all slot faces)

Both brackets keep **one-piece unbroken rigid PETG shells** that clear the
official `80/20 20-2020` STEP rails at `0.000 mm³` along their closed-cube
push-on paths, paired with **full-thickness solid `4.86 × 3.40 mm` 95A TPU
center slot keys** on every rail face (zero angled wedge slices) and **compliant
95A TPU T-nut standoff & anti-rotation cradles** on all 12 ports:

1. **`R075_Midrail` — One-piece push-on sliding mid-rail corner (`32.9%` TPU):**
   - **Rigid PETG clearance (`0.000 mm³`):** Preserves `R057`'s `45°` diagonal
     post-clearance heel cutout (`x - y >= 20.6 mm` / `y - x >= 20.6 mm`) on
     the supporting wings so the rigid PETG body clears all 3 rails across
     `d = 0..75 mm` diagonal push-on.
   - **ALL 6 M5×8 ports cradled (including BOTH vertical post holes):**
     - `2` vertical post ports (`Post_X`, `Post_Y`) carry compliant push-on
       `0.90 mm` flex TPU anti-rotation fins (`2.55 mm` tall) + `1.90 mm` soft
       standoff pillows + `12–13 mm` full-thickness solid `4.86 × 3.40 mm`
       vertical TPU glide keys.
     - `4` horizontal rail ports (`MidRail_X`, `MidRail_Y`) carry full-sided
       `3.60 mm` TPU anti-rotation fins + `1.90 mm` standoff pillows + a single
       clean centered `10 mm` full-thickness solid TPU wall key (`x/y = 37..47 mm`).
   - **Keyed supporting wings (bottom shelves):** Both supporting shelves carry
     **`24 mm` full-thickness solid `4.86 × 3.40 mm` 95A TPU center slot keys**
     (zero angled wedge slices).
2. **`R075_Crossbar` — One-piece unbroken push-on double-T wrap (`30.2%` TPU):**
   - **One solid unbroken C-wrap piece (NOT split):** Rigid PETG clears both
     perpendicular rails (`Perimeter_X` + `Crossbar_Y`) at `0.000 mm³` along
     the entire `+Y` push-on path (`d = 0..75 mm`), with a snug `20.20 mm`
     TPU-lined U-throat.
   - **ALL 6 inside top & bottom M5×8 ports cradled:** Every port (`(-24, 0)`,
     `(+24, 0)`, `(0, 34)` top & bottom) carries full-sided `4.64 mm` compliant
     push-on `0.90 mm` flex anti-rotation blades (`2.55 mm` tall) + `1.90 mm`
     soft standoff pillows + captive `Ø5.10 mm` TPU screw-retention collars.
   - **ALL 5 inside T-slot faces keyed with full-thickness solid `4.86 × 3.40 mm` TPU keys:**
     `Perimeter_X` (`24 mm` top & bottom), `Crossbar_Y` (`12 mm` top & bottom),
     and the `50 mm` back-spine TPU key entering `Perimeter_X`'s outward `-Y` slot.
3. **Standardized flush M5×8 bores & pure PETG Layer 1:**
   - All 12 bores use identical FDM-compensated tolerances (`2.80 mm` seat →
     `~2.45 mm` clamped, `Ø5.80 mm` PETG slip bore, `Ø5.10 mm` TPU grip bore,
     `Ø10.40 mm` chamfered counterbore) with `5.80 mm` walls (`6.50 mm` top
     crossbar flange) so all 12 `75-3581` BHSCS heads sit recessed.
   - Zero TPU vertices on Layer 1 (`2,573.7 mm²` pure PETG mid-rail base, TPU
     `Z_min = 1.00 mm`; `1,952.0 mm²` pure PETG crossbar spine base, TPU
     `Z_min = 2.95 mm`) → guaranteed 100% Green PETG brims in Snapmaker Orca.

## Promoted exports

- **Combined Snapmaker U1 2-part trial `.3mf` plate (1× Mid-Rail + 1× Crossbar):**
  [r075-enclosure-midrail-crossbar-u1.3mf](../../../exports/r075-enclosure-midrail-crossbar-u1.3mf)
  - Globally unique sub-object IDs (`1, 2, 3, 4` → `10, 20`), Slot 3 Yellow 95A
    TPU (`#F4C032`), Slot 4 Green PETG (`#2D9E59`), `enable_support=0`,
    `brim_type=outer_only` (`6 mm`, `0.1 mm` gap), `interlocking_beam=1`,
    `enable_prime_tower=1`, `ooze_prevention=1`, bed `70 °C`.
- **Native FreeCAD parts file:**
  [r075-enclosure-midrail-crossbar.FCStd](../../../exports/r075-enclosure-midrail-crossbar.FCStd)
- **Individual STLs:**
  [mid-rail PETG](../../../exports/r075-enclosure-midrail-petg.stl) ·
  [mid-rail TPU](../../../exports/r075-enclosure-midrail-tpu.stl) ·
  [crossbar PETG](../../../exports/r075-enclosure-crossbar-petg.stl) ·
  [crossbar TPU](../../../exports/r075-enclosure-crossbar-tpu.stl)

## Verification summary

| Check | `R075_Midrail` (1-piece) | `R075_Crossbar` (1-piece) |
| --- | --- | --- |
| Seated official `80/20 20-2020` STEP rail interference (PETG & TPU) | `0.000 mm³` (**passed**) | `0.000 mm³` (**passed**) |
| Rigid PETG closed-cube push-on path interference | `0.000 mm³` across 11 diagonal steps (**passed**) | `0.000 mm³` across 11 horizontal `+Y` steps (**passed**) |
| Cradled M5×8 ports / keyed T-slot faces | **`6/6` ports** (incl. 2 vertical post holes) · **keyed supporting wings** | **`6/6` inside ports** · **`5/5` T-slot faces** |
| Pre-loaded `75-3581` T-nuts vs rails, PETG & TPU | `0.000 mm³` (`1.63 mm³` clamped tip flex) (**passed**) | `0.000 mm³` (`1.41 mm³` clamped tip flex) (**passed**) |
| Flat Layer-1 bed contact (`Z < 0.05 mm`) | `2,573.7 mm²` 100% PETG (TPU `Z_min = 1.00 mm`) | `1,952.0 mm²` 100% PETG (TPU `Z_min = 2.95 mm`) |
| Watertight solid STLs & unbroken exterior PETG skin | **passed** | **passed** |
| **Physical push-on flex force, sliding feel & crossbar carry load** | **Untested** (pending physical print) | **Untested** (pending physical print & bench test) |
