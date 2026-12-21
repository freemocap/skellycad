# FreeMoCap Camera Cube Enclosure

> **Eyebrow:** FreeMoCap Hardware Documentation
> **Doc Type:** Product Guide

Modular 5-camera capture enclosure built from 17 uncut `500 mm` `80/20 20-2020` aluminum extrusions and multi-material **PETG + 95A TPU** 3D-printed structural joints.


## Frame & Mechanical Specifications

| Parameter | Value |
| --- | --- |
| Clear interior | `500 × 500 × 500 mm` (floor at `Z = 20 mm`) |
| Frame outer cube | `540 × 540 × 540 mm` (`17×` uncut `500 mm` `80/20 20-2020` rails) |
| Full envelope w/ arms | `~803 × 803 × 658 mm` (`4×` outward `R061` + upright top `R061` arm) |
| Corner joints (`8×`) | `R074` snapping PETG + 95A TPU inner/outer 3-way corners (`4`-lug end plugs, bead-and-groove edge snaps, `12` TPU T-nut cradles/corner) |
| Midrail centerline | `Z = 270 mm` (`250 mm` above floor; height-adjustable via `4× R075` PETG + 95A TPU sliding mid-rail corners) |
| Top crossbar & arm | Offset at `X = 167 mm` (`2× R075` PETG + 95A TPU double-T wraps) · upright full-size `R061` standard arm sticks `+110 mm` up & `+51 mm` over (`Z_lens = 604 mm`, clears top FOV) |

## Cameras, Optics & Hardware

| Parameter | Value |
| --- | --- |
| Cameras (`5×`) | USB3.0 AR0234 (`50 × 50 × 32 mm`, `5.76 × 3.60 mm` sensor) + mini cold-shoe ball head *(representative; final model selected per order)* |
| Lenses & lights | `2.8–12 mm` CS varifocal (`85.6° × 60.1°` @ `2.8 mm`) · `3×` LED packs |
| 5-cam overlap (`2.8 mm`) | `65.8%` floor (`≥4`: `84.3%`) · `71.2%` lower-200 mm volume (`≥4`: `78.4%`, `≥3`: `99.1%`) |
| Frame fasteners | `132×` `80/20 75-3581` M5×8 BHSCS + slide-in economy T-nuts (`96×` `R074` corners, `24×` `R075` mid-rails, `12×` `R075` crossbars; no tapped ends) |
| Mount fasteners | `28×` M2.5×25 screws + `38×` M2.5 hex nuts (`5×` `R061` saddles + `3×` `R053` snap shoes) |

## Technical Figures

### Fig. 1 — Assembled Enclosure & Capture Volume
- **Panel A:** A. Complete 5-Camera Cube Enclosure
- **Panel B:** B. Capture Volume & FOV Explorer
- **Image:** `images/fig1-assembled.png`
- **Caption:** Complete 5-camera cube enclosure with calibration floor reticle and scale mouse/rat reference (A) and exact 5-camera overlap polyhedron at 2.8 mm (B).

![Assembled 5-camera cube enclosure and 2.8 mm overlap volume](images/fig1-assembled.png)

### Fig. 2 — Dimensions & Multiview Envelope
- **Image:** `images/fig2-orthographic.png`
- **Caption:** Front (A), side (B), and top (C) orthographic envelope (lights and cables hidden) showing 500 mm clear interior and ~803 mm outer camera span.

![Front, side, and top orthographic views with millimeter dimensions](images/fig2-orthographic.png)

### Fig. 3 — Exploded Assembly
- **Image:** `images/fig3-exploded.png`
- **Caption:** Exploded enclosure assembly separated along mating axes. Numbers match the Bill of Materials table.

![Exploded assembly diagram](images/fig3-exploded.png)

### Fig. 4 — R061 Hinged Rail-Saddle Mounting & Camera
- **Image:** `images/fig5-saddle-mount.png`
- **Camera Image:** `images/fig5b-camera.png`
- **Caption:** Drop the R061 saddle over any 2020 rail without frame disassembly, clamp the hinged jaw, seat the camera cold-shoe ball head, and adjust the varifocal aperture, zoom, and focus rings. *Note: The camera shown is a representative model; the specific camera and lens hardware is decided based on the order.*

![Three-step R061 hinged rail-saddle clamping and camera seating sequence](images/fig5-saddle-mount.png)

## Saddle Mounting Steps

| Step | Title | Action |
| --- | --- | --- |
| 1 | 1. Hang & Swing Jaw | Hook `R061` saddle over rail (`Z = 270 mm` side or offset top crossbar) and swing hinged jaw `90°` closed underneath. |
| 2 | 2. Clamp 4× M2.5×25 | Tighten four M2.5×25 socket screws through top lugs into captive bottom hex nuts (`2×` pivot, `2×` latch). |
| 3 | 3. Seat Cold Shoe & Lock | Slide mini ball-head cold-shoe plate flush into the receiver pocket and thread the M2.5×25 crossbolt + nut. |

## Included STL Files

| # | Component | Qty | File | Size (mm) | Vol (cm³) |
| --- | --- | --- | --- | --- | --- |
| 1 | 80/20 `20-2020` Aluminum Extrusion (`500 mm`) | 17 | Purchased stock (uncut) | 20×20×500 | — |
| 2 | R074 Inner 3-Way Corner (PETG + 95A TPU) | 8 | `stls/r074-inner-corner-petg.stl` + `tpu.stl` | 80.4×80.4×31.8 | 45.4 |
| 2b | R074 Outer 3-Way Corner (PETG + 95A TPU) | 8 | `stls/r074-outer-corner-petg.stl` + `tpu.stl` | 86.5×86.5×34.3 | 42.0 |
| 3 | R075 Sliding Mid-Rail Corner (PETG + 95A TPU) | 4 | `stls/r075-midrail-corner-petg.stl` + `tpu.stl` | 81.8×81.8×38.0 | 33.4 |
| 4 | R075 Crossbar Double-T Wrap (PETG + 95A TPU) | 2 | `stls/r075-crossbar-wrap-petg.stl` + `tpu.stl` | 72.0×32.5×62.5 | 43.0 |
| 5 | R061 Saddle Arm (Standard · 51 mm) | 5 | `stls/r061-rail-saddle-standard-arm.stl` | 112.0×148.2×67.0 | 103.1 |
| 6 | R061 Hinged Saddle Jaw | 5 | `stls/r061-rail-saddle-jaw.stl` | 100.0×51.6×10.6 | 26.7 |
| 7 | R053 Snap-On Cold Shoe (+ LED Pack) | 3 | `stls/r053-snap-shoe.stl` | 29.5×22.8×32.0 | 11.3 |
| 7b | R053 Open-Loop Rail Clip (for Cold Shoe) | 3 | `stls/r053-open-rail-clip.stl` | 19.5×12.0×29.5 | 3.1 |
| 8 | R054 Tight Cable Clip (4.84 mm Throat) | 8 | `stls/r054-cable-clip.stl` | 20.8×29.5×12.0 | 3.2 |
| 9 | AR0234 Camera + Mini Ball Head | 5 | Purchased (`2.8–12 mm` CS + 1/4"-20) | 50×50×67 | — |

*Note:* Ready-to-slice Snapmaker U1 `.3mf` project files are included in `stls/`: **`enclosure-core-single-copy-u1.3mf`** (`2` plates, `9` parts — `1×` copy of every core printed part), **`enclosure-full-build-u1.3mf`** (`8` plates, `46` parts — complete 17-rail 5-camera enclosure), plus single-family trial plates **`r074-corners-snapmaker-u1.3mf`** (`1×` inner + `1×` outer corner) and **`r075-midrail-crossbar-snapmaker-u1.3mf`** (`1×` mid-rail corner + `1×` crossbar wrap). Items 1, 9, and the 3× LED packs (angled `42°` inward) are purchased hardware. Pair **`7b` (`r053-open-rail-clip.stl`)** with the `R053` snap-on cold shoe (`7`), and **`8` (`r054-cable-clip.stl`)** for USB3 cable retention.

## Frame Assembly & Cable Routing

- **Build outer cube first (`8× R074` pairs, `96× 80/20 75-3581`):** Start all 12 `M5 × 8` screws loosely into each corner's captive `Ø5.10 mm` TPU collars and thread the `75-3581` economy T-nuts 2–3 turns so they sit squarely inside their full-sided TPU cradles atop the `1.90 mm` standoff pillows; snap `R074` inner and outer halves together along the `40°` bead-and-groove seam, slide the 12 uncut `500 mm` rails straight onto the 4-lug T-profile end plugs, and tighten.
- **Install mid-rails, offset top bar & lights (`4× R075` mid-rails, `2× R075` crossbars, `36× 75-3581`):** Push the `4× R075` PETG + 95A TPU mid-rail corners onto the vertical posts (`Z = 270 mm`), seat the 4 mid-rails on the keyed TPU supporting wings, push `2× R075` crossbar wraps onto the top perimeter rails at `X = 167 mm` with the top crossbar seated in the `20.20 mm` TPU-lined throat, mount one full-size `R061` standard arm upright on the crossbar (`Z_lens = 604 mm`), and snap `3× R053` cold shoes onto **`3×` open-loop `r053-open-rail-clip.stl` clips** under the top perimeter rails for the LED packs.
- **Route unified USB cable harness:** Snap `8×` tight-throat `R054` cable clips (`r054-cable-clip.stl`) onto the exterior/underside faces of the mid-rails, top crossbar, and back-left corner post; dress all 5 camera USB3 leads through the clips to converge down the back-left corner into one bundled trunk exiting the frame.

## 3D Printing & Verification Notes

- **Multi-material structural joints (`R074` & `R075` on Snapmaker U1):** Print in **PETG + 95A TPU** using the included `.3mf` plates (`Slot 3 = 95A TPU`, `Slot 4 = PETG`), `0.4 mm` nozzle, `0.2 mm` layer height, `4` wall loops, `30%` gyroid infill, `enable_support=0`, `interlocking_beam=1`, `enable_prime_tower=1`, `ooze_prevention=1`, `6 mm` outer PETG brim (`0.1 mm` gap), `70 °C` Textured PEI plate. All four multi-material parts have 100% pure PETG Layer-1 bases.
- **Single-material mounts & clips (`R061`, `R053`, `R054`):** Print in PETG, `0.4 mm` nozzle, `0.2 mm` layer height, `4` perimeters, `25%` gyroid infill. Print `R061` arms flat on the saddle back; jaw prints flat with no supports. Test-fit M2.5 hex nuts into `R061` and `R053` pockets before mounting.
- **Optional accessories (`designs/enclosure/exports/`):** `R001` 95A TPU slip-on 2020 rail end stopper + fit ring (`r001-enclosure-tpu-end-stopper.stl`) and compact-drop `R061` saddle variant are maintained in `designs/enclosure/exports/`.
- **Verification status:** Unified 17-rail `R074 + R075` cube verified at `0.000 mm³` CAD interference against official `80/20 20-2020` and `75-3581` STEP models; confirm physical print fit on one `R074` corner pair, one `R075` trial plate, and one `R061` saddle before batch-printing.
