# FreeMoCap Monocular Rodent Eye Tracker

> **Eyebrow:** FreeMoCap Hardware Documentation
> **Doc Type:** Hardware Overview & Print Pack
> **Units:** Millimeters (mm)
> **Page 2 Title:** Components & Baseplate Interface
> **Page 3 Title:** Mounting, Alignment & Printing

Tethered head-mounted monocular pupil tracker for freely behaving mice. Cement the baseplate to the intact skull; attach the camera carrier for recording sessions.

> **Files:** Open **[freemocap-monocular-rodent-eye-tracker.html](freemocap-monocular-rodent-eye-tracker.html)** for interactive 3D views, or **[freemocap-monocular-rodent-eye-tracker.pdf](freemocap-monocular-rodent-eye-tracker.pdf)** to print. Edit `freemocap-monocular-rodent-eye-tracker.md` and run `python build-freemocap-monocular-rodent-eye-tracker.py` to rebuild.

## Mechanical & Mass Specifications

| Parameter | Value |
| --- | --- |
| Total mass | ~3.5 g (assembly + electronics) |
| Baseplate mass | ~0.3 g (PA12 Nylon; 286 mm³) |
| Envelope (L × W × H) | `28.7 × 49.6 × 24.7 mm` |
| Height above skull | `22.3 mm` |
| Baseplate size | `10.2 × 11.8 × 9.2 mm` (~21.9 mm² contact) |

## Optics, Hardware & Fabrication

| Parameter | Value |
| --- | --- |
| Camera electronics | Main PCB (JST-SH 4-pin), flex ribbon, sensor PCB, M4 lens, dual IR LEDs |
| Tether | JST-SH 4-pin plug; loops over top of cap and routes upward through enclosure roof |
| Optical mount | Articulated ball-joint cradle |
| Retention hardware | 2× M2 × 3 mm brass heat-set insert, 2× M2 × 4 mm set screw (0.9 mm hex) |
| Fixation | Dental cement on dorsal skull (no craniotomy) |
| Fabrication | SLS PA12 Nylon (production); FDM PLA ~0.2 mm w/ supports (test print) |

## Sample Data

- **Eye camera view:** [animal-mouse-eye.mp4](https://shop.freemocap.org/sfn/animal-mouse-eye.mp4)
- **External view (freely moving mouse):** [animal-mouse-external.mp4](https://shop.freemocap.org/sfn/animal-mouse-external.mp4)

## Technical Figures

### Fig. 1 — Assembled Overview
- **Panel A:** A. Adult Mouse (86 mm body)
- **Panel B:** B. Skull Reference & Optical Axis
- **Image:** `images/fig1-assembled.png`
- **Caption:** Assembled tracker on adult C57BL/6J mouse (A) and skull reference (B).

![Adult mouse model and skull reference](images/fig1-assembled.png)

### Fig. 2 — Dimensions & Multiview Envelope
- **Image:** `images/fig2-orthographic.png`
- **Caption:** Front (A), left side (B), and top (C) dimensions.

![Front, side profile, and top views with millimeter dimensions](images/fig2-orthographic.png)

### Fig. 3 — Exploded Assembly
- **Image:** `images/fig3-exploded.png`
- **Caption:** Exploded assembly. Numbers match the parts table.

![Exploded assembly diagram](images/fig3-exploded.png)

### Fig. 4 — Baseplate Interface
- **Image:** `images/fig4-baseplate.png`
- **Caption:** Flat underside for trimming (A) and skull-contoured underside (B, C).

![Uncut baseplate, skull-contoured baseplate with hardware, and contoured underside](images/fig4-baseplate.png)

### Fig. 5 — Session Attach & Detach
- **Image:** `images/fig5-attach-detach.png`
- **Caption:** Carrier pivots on the 5° front dovetail rim; reverse steps 3 → 1 to detach.

![Three-step attach and detach sequence](images/fig5-attach-detach.png)

### Fig. 6 — Camera Orientation & Lens Focus
- **Image:** `images/fig6-orient-focus.png`
- **Caption:** Set orientation and focus on the printed skull or mouse model before mounting on an animal.

![Side-by-side camera orientation and M4 lens focus diagrams with simulated camera views](images/fig6-orient-focus.png)

## Baseplate Variants

| Panel | Title | File | Details |
| --- | --- | --- | --- |
| A | A. Uncut (Flat) | `stls/baseplate-uncut.stl` | 10.2 × 11.8 × 10.5 mm |
| B | B. Skull-Contoured | `stls/baseplate-contoured.stl` | 10.2 × 11.8 × 9.2 mm · Hardware installed |
| C | C. Contoured Underside | `stls/baseplate-contoured.stl` | ~21.9 mm² contact area |

## Attach & Detach Steps

| Step | Title | Action |
| --- | --- | --- |
| 1 | 1. Tilt In | Back out set screw ~2 turns (~0.85 mm). Approach tilted ~12–16° rear-up. |
| 2 | 2. Rotate Flat | Hook front lip onto baseplate rim and rotate rear down into pocket. |
| 3 | 3. Lock Screw | Tighten set screw (0.9 mm hex) until seated against stem. |

## Orient & Focus Steps

| Panel | Title | Action |
| --- | --- | --- |
| A | A. Camera Orientation (Ball Joint) | Mount on the printed skull or mouse model, loosen the ball-joint screw, aim at the eye, and tighten (0.9 mm hex). |
| B | B. Lens Focus (M4 Adjuster) | Lenses come preset; use the M4 lens adjuster on the reference model to adjust focus as needed. |

## Included STL Files

| # | Component | File | Size (mm) | Vol (mm³) |
| --- | --- | --- | --- | --- |
| 1 | PCB Cap | `stls/pcb-cap.stl` | 37.8×7.5×13.6 | 657 |
| 2 | Camera Electronics | Main PCB, flex, M4 lens, IR LEDs | Reference | — |
| 3 | Camera Carrier & Holder | `stls/camera-carrier-and-holder.stl` | 50.2×27.7×22.7 | 1713 |
| 4 | Sensor Clip | `stls/sensor-clip.stl` | 9.0×4.1×5.4 | 63 |
| 5 | Baseplate (Contoured) | `stls/baseplate-contoured.stl` | 10.2×11.8×9.2 | 286 |
| 5b | Baseplate (Uncut) | `stls/baseplate-uncut.stl` | 10.2×11.8×10.5 | 328 |
| 6 | M2 Hardware (2×) | 2× brass insert (M2×3) + 2× DIN 913 screw (M2×4) | Reference | — |
| 7 | Skull + Baseplate Reference | `stls/skull-and-baseplate-reference.stl` | 24.0×12.3×20.8 | 1458 |
| T | M4 Lens Adjuster | `stls/m4-lens-adjuster.stl` | 7.3×23.8×3.0 | 224 |

*Note:* Items 2 and 6 are non-printed reference hardware. Item T is a printable focus wrench (Fig. 6).

## Skull Attachment & Baseplating

- **Install inserts first:** Press M2 × 3 mm brass inserts flush into both Ø 2.9 × 3.25 mm bores (baseplate rear lug and carrier ball joint) before assembly.
- **Cement baseplate:** Position `baseplate-contoured.stl` as in `skull-and-baseplate-reference.stl` (or trim `baseplate-uncut.stl`).
- **Reference protocol:** Adapt surgery instructions from UCLA Miniscope baseplating guide — https://miniscope.org/wiki/Guide/Surgery_and_baseplating#Baseplating_procedure_(V4)

## 3D Printing Notes

- **Print-in-place carrier:** `camera-carrier-and-holder.stl` contains two bodies (carrier + ball-joint holder) separated with a small internal gap.
- **Test prints (FDM):** PLA at ~0.2 mm layers with supports; take care around the ball joint and M2 bores.
- **Production:** SLS PA12 Nylon for joint clearance and insert retention.
