# FreeMoCap Camera Cube Enclosure

> **Eyebrow:** FreeMoCap Hardware Documentation
> **Doc Type:** Product Guide

Modular 5-camera capture enclosure built from 17 segments 2020 aluminum extrusions and 3D-printed joints. 


## Frame & Mechanical Specifications

| Parameter | Value |
| --- | --- |
| Clear interior | `500 × 500 × 500 mm` (floor at `Z = 20 mm`) |
| Frame outer cube | `540 × 540 × 540 mm` (17× uncut `500 mm` 2020 rails) |
| Full envelope w/ arms | `~803 × 803 × 658 mm` (4× outward `R061` + upright top `R061` arm) |
| Midrail centerline | `Z = 270 mm` (`250 mm` above floor; height-adjustable via `R057`) |
| Top crossbar & arm | Offset at `X = 167 mm` (`R060` wraps) · upright full-size `R061` standard arm sticks `+110 mm` up & `+51 mm` over (`Z_lens = 604 mm`, clears top FOV) |

## Cameras, Optics & Hardware

| Parameter | Value |
| --- | --- |
| Cameras (5×) | USB3.0 AR0234 (`50 × 50 × 32 mm`, `5.76 × 3.60 mm` sensor) + mini cold-shoe ball head *(representative; final model selected per order)* |
| Lenses & lights | `2.8–12 mm` CS varifocal (`85.6° × 60.1°` @ `2.8 mm`) · `3×` LED packs |
| 5-cam overlap (`2.8 mm`) | `65.8%` floor (`≥4`: `84.3%`) · `71.2%` lower-200 mm volume (`≥4`: `78.4%`, `≥3`: `99.1%`) |
| Frame fasteners | `78×` M5×8 + 2020 T-nuts (`48×` corners, `24×` `R057`, `6×` `R060`; no tapped ends needed) |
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
| 1 | 2020 Aluminum Extrusion (`500 mm`) | 17 | Purchased stock (uncut) | 20×20×500 | — |
| 2 | 3-Way 6-Screw Corner Bracket | 8 | `stls/corner-3way-6screw.stl` | 55.0×55.0×55.0 | 38.5 |
| 2b | Outer Corner Bumper Cap (Concept) | 8 | `stls/corner-outer-cap-concept.stl` | 36.0×36.0×36.0 | 14.2 |
| 3 | R057 Sliding Midrail Corner | 4 | `stls/r057-midrail-corner.stl` | 80.5×80.5×36.0 | 26.6 |
| 4 | R060 Crossbar Double-T Wrap | 2 | `stls/r060-crossbar-wrap.stl` | 72.0×31.7×62.5 | 38.0 |
| 5 | R061 Saddle Arm (Standard · 51 mm) | 5 | `stls/r061-rail-saddle-standard-arm.stl` | 112.0×148.2×67.0 | 103.1 |
| 6 | R061 Hinged Saddle Jaw | 5 | `stls/r061-rail-saddle-jaw.stl` | 100.0×51.6×10.6 | 26.7 |
| 7 | R053 Snap-On Cold Shoe (+ LED Pack) | 3 | `stls/r053-snap-shoe.stl` | 29.5×22.8×32.0 | 11.3 |
| 7b | R053 Open-Loop Rail Clip (for Cold Shoe) | 3 | `stls/r053-open-rail-clip.stl` | 19.5×12.0×29.5 | 3.1 |
| 8 | R054 Tight Cable Clip (4.84 mm Throat) | 8 | `stls/r054-cable-clip.stl` | 20.8×29.5×12.0 | 3.2 |
| 9 | AR0234 Camera + Mini Ball Head | 5 | Purchased (`2.8–12 mm` CS + 1/4"-20) | 50×50×67 | — |

*Note:* Items 1, 9, and the 3× LED packs (angled `42°` inward) are purchased hardware. Use the **open-loop rail clip (`7b`, `r053-open-rail-clip.stl`)** with the `R053` snap-on cold shoe (`7`), and the **tight-throat cable clip (`8`, `r054-cable-clip.stl`)** for retaining USB camera cables along the 2020 rails. All five cameras use the identical full-size `R061` standard saddle arm (`5`) and hinged jaw (`6`).

## Frame Assembly & Cable Routing

- **Build outer cube first:** Bolt the 12 outer 500 mm rails to the 8 internal 3-way 6-screw corner brackets (`6×` M5×8 + 2020 T-nuts per corner; no end-tapping), then seat the 8 outer corner bumper caps (`2b`) onto the open corner pockets.
- **Install midrails, offset top bar & lights:** Slide the 4 `R057` corners onto the vertical posts (`Z = 270 mm`), bolt in the 4 midrails, clamp the top crossbar at `X = 167 mm` with `2× R060` wraps, mount one full-size `R061` standard arm upright on the side of the crossbar (sticking `+110 mm` up and `+51 mm` over so the side-mounted ball head holds the overhead camera dead-center at `Z = 604 mm` pointing straight down with an unobstructed FOV), and snap `3× R053` cold shoes onto **`3×` open-loop `r053-open-rail-clip.stl` clips** under the top perimeter rails for the LED packs.
- **Route unified USB cable harness:** Snap `8×` tight-throat `R054` cable clips (`r054-cable-clip.stl`) onto the exterior/underside faces of the midrails, top crossbar, and back-left corner post; dress all 5 camera USB3 leads through the clips to converge down the back-left corner into one bundled trunk exiting the frame.

## 3D Printing & Verification Notes

- **Recommended settings:** PETG or PLA+, `0.4 mm` nozzle, `0.2 mm` layer height, `4` perimeters, `25%` gyroid infill. Print `R061` arms flat on the saddle back; jaw prints flat with no supports.
- **Clip pairing & nut traps:** Print **`3× r053-open-rail-clip.stl`** (open hook) for the snap-on cold shoes and **`8× r054-cable-clip.stl`** (tight `4.84 mm` throat) for cable retention — the tight cable clip will not accept the `R053` cold shoe. Test-fit M2.5 hex nuts into `R061` and `R053` pockets before mounting.
- **Optional accessories (`designs/enclosure/exports/`):** Alternative `R066` 3 mm wall corner cap (`r066-enclosure-corner-cap.stl`), `R001` 95A TPU slip-on 2020 rail end stopper + fit ring (`r001-enclosure-tpu-end-stopper.stl`), and compact-drop `R061` saddle variant are maintained in `designs/enclosure/exports/`.
- **Verification status:** Complete 17-rail assembly verified at `0.000 mm³` CAD interference across all 14 structural, saddle, camera, and LED checks; confirm physical print fit on one corner and saddle before batch-printing.
