# ChArUco Edge Frame — R002 Physical Fit-Test Kit

Print-ready STLs (millimeters, grounded at `Z = 0`) for testing flush / in-flute edge attachment on a real 4 mm corrugated plastic FreeMoCap ChArUco board using a **Snapmaker U1**.

## Files in this kit

| File | Qty | Material | Purpose |
| --- | --- | --- | --- |
| `01-flute-rail-zerolip-80mm-petg.stl` + `...-tpu.stl` *(or `...-single-material.stl`)* | 1 | PETG + 95A TPU *(or PETG only)* | Open-flute edge test with 0.0 mm face overlap and 3 tapered fingers |
| `02-side-rail-blades-zerolip-80mm.stl` | 1 | PETG | Closed-flute side edge test with 0.0 mm overlap and 3 thin spear-blade tabs |
| `03-corner-cap-microlip-50mm-petg.stl` + `...-tpu.stl` *(or `...-single-material.stl`)* | 1 | PETG + 95A TPU *(or PETG only)* | 90° corner cap with a **1.2 mm micro-lip** to A/B test against the 0.0 mm rails |
| `04-snap-joiner-pin.stl` | 2 | PETG | Hidden axial double-ended click pins joining the corner to both rails |
| `05-flute-fit-gauge.stl` | 1 | PETG | 4-finger stepped gauge (**2.8, 3.0, 3.2, 3.4 mm**, marked with 1–4 top pips) |

## Snapmaker U1 slicing notes

- **Orientation:** All parts are already flat on `Z = 0` (`7.6 mm` max height).
- **Multi-material alignment:** Drag each `*-petg.stl` and matching `*-tpu.stl` together into Snapmaker Orca / OrcaSlicer as a **single multi-part object**; they share an exact origin. Assign PETG to Toolhead 1 and 95A TPU to Toolhead 2. (For a quick single-material test first, print the `*-single-material.stl` files in PETG.)
- **Supports:** Enable **Normal / Snug, On build plate only** supports. Only the hidden undersides of the fingers/blades (`~2.3 mm` off the plate) need support—every visible exterior face and both internal snap-pin sockets print support-free. If you have PLA on a spare toolhead, you can use PLA as a zero-gap support interface for effortless peel-off.
- **Settings:** 0.20 mm layer height, 3 walls, 20% gyroid infill. Total filament for the whole kit is ~30–35 g.

## What to test on the physical board

1. **Flute Fit Gauge (`05`):** Test fingers 1–4 (2.8 → 3.4 mm) one at a time in the open flutes and note which pip count gives the best snug push-in fit.
2. **Flute Rail (`01`):** Slide all 3 fingers into the open flutes simultaneously to check pitch clearance and TPU grip retention.
3. **Side Blade Rail (`02`):** Try pressing onto the closed-flute side edge both directly and with a small hobby-knife starter nick to check for any edge denting.
4. **Corner A/B (`03` + `04`):** Click both snap pins into the corner and rails; compare the **1.2 mm micro-lip** on the corner against the **0.0 mm zero-lip** on the rails right against the printed ChArUco artwork.
