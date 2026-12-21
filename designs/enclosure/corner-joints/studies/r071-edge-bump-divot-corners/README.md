# R071 — Continuous Edge Bump-and-Divot Multi-Material 80/20 20-2020 Corners (PETG + 95A TPU)

Candidate multi-material inner + outer 3-way corner system featuring the sleek
**R068 open triangular cutout silhouette** with **100% solid unbroken exterior
skin**, a **24 mm continuous 95A TPU concave divot** along each outer cutout edge,
and a **flush inner-corner outer lip** carrying a matching **21.5 mm smooth bump**
that snaps directly into the TPU divot.

![R071 edge bump-and-divot multi-material corners overview](../../../docs/images/r071-edge-bump-divot-corners.png)

## Design highlights

1. **Long continuous edge bump-and-divot snap interface (no protruding tabs or through-holes):**
   - **Outer corner (`R071_Outer`):** Preserves the sleek `R068` cutout shape
     (`WEB_START = 44.0 mm`, `x + y = 64.0 mm`) with `1.25 mm` of unbroken solid
     green PETG outer skin on all three exterior faces. Each 45° cutout edge carries
     a `24.0 mm` long T-anchored **95A TPU cushion strip** sculpted with a smooth
     `2.20 mm` deep concave **divot** behind a subtle rounded TPU snap crest.
   - **Inner corner (`R071_Inner`):** Adds three flush outer triangular lips
     (`z in [-4.95, 0]`) that drop cleanly into `R071_Outer`'s open cutouts, each
     carrying a matching **`21.5 mm` long smooth PETG bump (ridge)** along its
     inner 45° edge. During diagonal `(-1, -1, -1)` assembly, the bump glides past
     the 95A TPU snap crest (`~0.53 mm` elastic TPU flex across the full edge,
     `8.559 mm³` mid-snap TPU flex across all three edges) and snaps cleanly into
     the matching divot with `0.000 mm³` PETG-to-PETG collision.
2. **Form-fitting 80/20 `20-2020` & multi-material TPU architecture:**
   - Sculpted 4-lug T-profile + `Ø3.88 × 5.20 mm` center-pin 80/20 rail-end plugs.
   - Deeper `3.50 mm` (outer) & `3.20 mm` (inner, diagonal-beveled) 95A TPU T-slot keys.
   - `5.20 mm` outer wall with `1.75 mm` (`33.7%`) continuous TPU (`30.69 cm³` PETG +
     `14.59 cm³` TPU = `32.2%` TPU) and flush `75-3581` M5×8 BHSCS heads.
   - Continuous `1.50 mm` 95A TPU rail coating (`37.30 cm³` PETG + `7.77 cm³` TPU =
     `17.2%` TPU) + T-anchors + captive `Ø4.70 mm` TPU grip collars on `R071_Inner`.

## Promoted exports

- **Combined Snapmaker U1 `.3mf` plate:** [r071-enclosure-bump-divot-corners-u1.3mf](../../../../../../archive/enclosure/superseded-corner-exports/r071-enclosure-bump-divot-corners-u1.3mf)
  - Globally unique sub-object IDs (`1, 2, 3, 4` → `10, 20`), Slot 3 Yellow 95A TPU
    (`#F4C032`), Slot 4 Green PETG (`#2D9E59`), `enable_support=0`,
    `interlocking_beam=1`, `enable_prime_tower=1`, `ooze_prevention=1`, bed `70 °C`.
- **Native FreeCAD parts file:** [r071-enclosure-bump-divot-corners.FCStd](../../../../../../archive/enclosure/superseded-corner-exports/r071-enclosure-bump-divot-corners.FCStd)
- **Individual STLs:** [outer PETG](../../../../../../archive/enclosure/superseded-corner-exports/r071-enclosure-outer-petg.stl) · [outer TPU](../../../../../../archive/enclosure/superseded-corner-exports/r071-enclosure-outer-tpu.stl) · [inner PETG](../../../../../../archive/enclosure/superseded-corner-exports/r071-enclosure-inner-petg.stl) · [inner TPU](../../../../../../archive/enclosure/superseded-corner-exports/r071-enclosure-inner-tpu.stl)

## Verification summary

| Check | Result |
| --- | --- |
| Official `80/20 20-2020` STEP rail interference (3 rails × 4 bodies) | `0.000 mm³` (**passed**) |
| Diagonal `(+1,+1,+1)` snap-insertion trajectory (`gap = 0..40 mm`) vs rails & Outer PETG | `0.000 mm³` (**passed**) |
| Outer exterior skin unbroken (`>= 1.25 mm` solid PETG, zero through-holes) | **passed** |
| Mid-snap continuous edge bump-over-TPU-crest flex | `8.559 mm³` (**passed**, seated clear) |
| All 12 official `80/20 75-3581` M5×8 screws & economy T-nuts | `0.000 mm³` collision (**passed**) |
| Mesh overhang audit (`> 55°`, non-bore) | Inner PETG `0.00 mm²`, Inner TPU `0.00 mm²`, Outer vertical wings `0.00 mm²` (bottom divot crest is a `2.2 mm` chamfer) |
| **Physical print fit & snap-ridge feel on Snapmaker U1** | **Untested** (pending physical print) |
