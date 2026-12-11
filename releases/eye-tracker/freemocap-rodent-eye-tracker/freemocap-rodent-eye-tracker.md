# FreeMoCap Rodent Eye Tracker

> **Eyebrow:** FreeMoCap Hardware Documentation
> **Doc Type:** Product Guide
> **Units:** Millimeters (mm)
> **Page 2 Title:** Variants, Components & Baseplate Interface
> **Page 3 Title:** Mounting, Camera Options & Printing

Modular, tethered head-mounted rodent pupil and world-view tracking hardware for freely behaving mice and rats. Cement the baseplate to the intact skull; attach a matched monocular, binocular dual-eye, or eye + world camera carrier for recording sessions.

## Configuration Matrix

| Configuration | Species | Cameras | Envelope (L × W × H) | Selection & Validation Status |
| --- | --- | --- | --- | --- |
| **Monocular (`R19`)** | Mouse | 1× Eye Camera | `28.7 × 49.6 × 24.7 mm` (~3.5 g) | **Selected** (`ET-MOUSE-RAISED-TARGET-R19`) · Geometry passed; physical fit partial |
| **Binocular Dual-Eye (`R43`)** | Rat | 2× Eye Cameras (L + R) | `37.9 × 81.7 × 26.4 mm` | **Review candidate** (`ET-RAT-LOWERED-CAMERAS-R43`) · Geometry & mesh checks passed; physical fit untested |
| **Eye + World (`W06`)** | Rat | 1× Eye + 1× World Camera | `33.3 × 60.9 × 30.5 mm` | **Review candidate** (`ET-RAT-EYE-WORLD-PRINT-W06`) · Geometry & `0.333 mm` joint checks passed; physical fit untested |

## Swappable Camera Modules

| Camera Module | Sensor & Optics | Envelope (mm) | Status |
| --- | --- | --- | --- |
| **Pupil Core Eye (`R08`)** | 200 Hz IR eye camera · M4 lens · Dual IR LEDs · JST-SH 4-pin flex | `9.0 × 79.2 × 4.0 mm` (unfolded) | **Selected** COTS mating module (`CAMERA-DUMMY-R08` optical datum) |
| **OV9281 Slim-Flex (`R11`)** | OV9281 global-shutter mono · Bent rigid-flex · Dual IR LEDs | `40.7 × 14.0 × 35.6 mm` (bent) | **Draft** open-hardware candidate (unfabricated; mechanical fit study) |

## Mechanical & Fabrication Specifications

| Parameter | Value |
| --- | --- |
| Baseplate fixation | Dental cement on intact dorsal skull (no craniotomy); contoured or flat uncut variants |
| Optical articulation | Captive print-in-place ball-and-socket cradles (`0.333 mm` CAD joint clearance) |
| Retention hardware | `2×` M2 × 3 mm brass heat-set inserts + `2×` M2 × 4 mm set screws (`0.9 mm` hex, mouse `R19`) |
| Tether routing | JST-SH 4-pin plug loops dorsally over cap and routes upward through enclosure roof |
| Production fabrication | SLS PA12 Nylon recommended for joint release clearance and heat-set insert retention |
| Evaluation printing | FDM PLA/PETG (`0.2 mm` layers) or resin with supports kept out of ball-socket gaps |

## Sample Data

- **Eye camera view (Mouse R19):** [animal-mouse-eye.mp4](https://shop.freemocap.org/sfn/animal-mouse-eye.mp4)
- **External view (Freely moving mouse):** [animal-mouse-external.mp4](https://shop.freemocap.org/sfn/animal-mouse-external.mp4)

## Technical Figures

### Fig. 1 — Interactive Rodent Eye Tracker Workbench
- **Panel A:** A. Adult Mouse (Monocular R19)
- **Panel B:** B. Skull Reference & Optical Axes
- **Image:** `images/fig1-assembled.png`
- **Caption:** Swappable 3D rodent eye-tracker workbench (Mouse Monocular R19, Rat Binocular Dual-Eye R43, and Rat Eye + World W06) with Mouse/Rat anatomy, camera modules, optical axes, and live explode.

![Assembled rodent eye tracker on mouse model and skull reference](images/fig1-assembled.png)

### Fig. 2 — Dimensions & Multiview Envelope
- **Image:** `images/fig2-orthographic.png`
- **Caption:** Front (A), left side (B), and top (C) orthographic envelope of the selected Mouse Monocular R19 assembly (`28.7 × 49.6 × 24.7 mm`).

![Front, side profile, and top views with millimeter dimensions](images/fig2-orthographic.png)

### Fig. 3 — Exploded Assembly & Variant Print Packs
- **Image:** `images/fig3-exploded.png`
- **Caption:** Exploded assembly along mating axes. Numbers match the Bill of Materials table; switch tracker configurations in the interactive HTML to inspect each variant's parts.

![Exploded assembly diagram](images/fig3-exploded.png)

### Fig. 4 — Baseplate Interface & Rat W06 Captive Print Layout
- **Image:** `images/fig4-baseplate.png`
- **Layout Image:** `images/w06-print-layout.png`
- **Caption:** Flat uncut baseplate for trimming (A) and skull-contoured baseplate with installed M2 hardware (B, C). Dual-camera rat variants (R43 & W06) print with captive holders locked inside their sockets.

![Uncut baseplate, skull-contoured baseplate with hardware, and contoured underside](images/fig4-baseplate.png)

### Fig. 5 — Session Attach & Detach
- **Image:** `images/fig5-attach-detach.png`
- **Caption:** Carrier pivots on the 5° front dovetail rim; reverse steps 3 → 1 to detach.

![Three-step attach and detach sequence](images/fig5-attach-detach.png)

### Fig. 6 — Camera Orientation & Lens Focus
- **Image:** `images/fig6-orient-focus.png`
- **Caption:** Pre-aim the ball-joint cradle and focus the M4 lens on the printed skull reference model before mounting on an animal.

![Side-by-side camera orientation and M4 lens focus diagrams with simulated camera views](images/fig6-orient-focus.png)

## Baseplate Variants

| Panel | Title | File | Details |
| --- | --- | --- | --- |
| A | A. Uncut (Flat) | `stls/monocular-mouse-r19/baseplate-uncut.stl` | `10.2 × 11.8 × 10.5 mm` |
| B | B. Skull-Contoured | `stls/monocular-mouse-r19/baseplate-contoured.stl` | `10.2 × 11.8 × 9.2 mm` · Hardware installed |
| C | C. Contoured Underside | `stls/monocular-mouse-r19/baseplate-contoured.stl` | `~21.9 mm²` contact area |

## Attach & Detach Steps

| Step | Title | Action |
| --- | --- | --- |
| 1 | 1. Tilt In | Back out set screw ~2 turns (~0.85 mm). Approach tilted ~12–16° rear-up. |
| 2 | 2. Rotate Flat | Hook front lip onto baseplate rim and rotate rear down into pocket. |
| 3 | 3. Lock Screw | Tighten set screw (0.9 mm hex) until seated against stem. |

## Orient & Focus Steps

| Panel | Title | Action |
| --- | --- | --- |
| A | A. Camera Orientation (Ball Joint) | Mount on the printed skull reference model, loosen the ball-joint screw, aim at the eye (or forward world scene), and tighten (0.9 mm hex). |
| B | B. Lens Focus (M4 Adjuster) | Lenses come preset; use the printable M4 lens adjuster on the reference model to fine-tune focus as needed. |

## Included STL Files

| # | Variant | Component | File | Notes |
| --- | --- | --- | --- | --- |
| 1 | Mouse R19 | PCB Cap | `stls/monocular-mouse-r19/pcb-cap.stl` | Encloses main PCB & JST-SH plug |
| 2 | Mouse R19 | Camera Carrier & Holder | `stls/monocular-mouse-r19/camera-carrier-and-holder.stl` | Print-in-place (2 shells); keep locked |
| 3 | Mouse R19 | Sensor Clip | `stls/monocular-mouse-r19/sensor-clip.stl` | Snap-fit sensor PCB clip |
| 4 | Mouse R19 | Baseplate (Contoured / Uncut) | `stls/monocular-mouse-r19/baseplate-contoured.stl` | Also includes `baseplate-uncut.stl` |
| 5 | Mouse R19 | Skull + Baseplate Reference | `stls/monocular-mouse-r19/skull-and-baseplate-reference.stl` | Bench alignment & focus reference |
| T | Shared | M4 Lens Adjuster | `stls/monocular-mouse-r19/m4-lens-adjuster.stl` | Printable M4 focus wrench |
| B1 | Rat R43 | Carrier + Two Captive Holders | `stls/binocular-rat-r43/RAT-R43-carrier-and-two-holders.stl` | Print-in-place (3 shells); keep locked |
| B2 | Rat R43 | Combined Plate (Carrier + Holders + Clips) | `stls/binocular-rat-r43/RAT-R43-carrier-holders-and-clips.stl` | 5 shells; individual L/R clips also included |
| B3 | Rat R43 | Skull Baseplate | `stls/binocular-rat-r43/RAT-R43-separate-baseplate.stl` | Separate rat skull baseplate |
| W1 | Rat W06 | Carrier + Captive Eye & World Holders | `stls/eye-world-rat-w06/RAT-W06-PIP-carrier-with-captive-holders.stl` | Print-in-place (3 shells, `0.333 mm` gap) |
| W2 | Rat W06 | Complete Hardware Plate | `stls/eye-world-rat-w06/RAT-W06-PIP-all-hardware.stl` | 6 shells (eye/world clips & baseplate also separate) |

*Note:* Pupil Core camera electronics and M2 brass inserts / DIN 913 set screws are purchased COTS mating components. All three variant STL subfolders are hash-verified against their native FreeCAD checkpoints.

## Skull Attachment & Baseplating

- **Install inserts first (Mouse R19):** Press M2 × 3 mm brass inserts flush into both Ø 2.9 × 3.25 mm bores (baseplate rear lug and carrier ball joint) before assembly.
- **Cement baseplate:** Position the contoured baseplate against the dorsal skull using the reference skull model (or trim `baseplate-uncut.stl` to fit).
- **Reference protocol:** Adapt surgical fixation procedures from the UCLA Miniscope baseplating guide — https://miniscope.org/wiki/Guide/Surgery_and_baseplating#Baseplating_procedure_(V4)

## 3D Printing & Verification Notes

- **Keep captive ball-joint assemblies locked:** Every carrier + holder STL (`Mouse R19` 2-shell, `Rat R43` 3-shell, `Rat W06` 3-shell) must be imported as a single multi-shell object at **100% scale in millimeters** — never split, auto-arrange, or Boolean-union the balls into sockets.
- **Supports & material:** SLS PA12 Nylon is recommended for joint clearance and insert retention. For FDM test prints (`~0.2 mm` layers), exclude supports from inside the `0.333 mm` ball-and-socket gaps.
- **Validation honesty:** Mouse `R19` is the selected assembly (physical fit partial). Rat `R43` and Rat `W06` are geometry-verified review candidates whose physical print release and animal fit remain untested.
