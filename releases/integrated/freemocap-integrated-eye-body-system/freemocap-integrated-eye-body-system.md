# FreeMoCap Integrated Eye & Body Tracking System

> **Eyebrow:** FreeMoCap Hardware Documentation
> **Doc Type:** Integrated System Guide
> **Units:** Millimeters (mm)
> **Page 2 Title:** Optical Coexistence, Tether Routing & Combined BOM

Simultaneous 3D multi-camera body tracking and head-mounted rodent pupil/world tracking in one modular architecture — combining the 5-camera 17-rail 2020 Camera Cube Enclosure with any FreeMoCap Rodent Eye Tracker (`Mouse Monocular R19`, `Rat Binocular Dual-Eye R43`, or `Rat Eye + World W06`).

## Integrated System Presets

| Preset | Subject & Eye Rig | Capture Enclosure | Optical & Tether Profile | Status |
| --- | --- | --- | --- | --- |
| **Mouse Eye + Body** | Mouse · Monocular `R19` (`1×` eye cam, ~3.5 g) | `0.50 m` clear cube (`500 mm` rails, `5×` AR0234) | Dorsal JST-SH tether exits roof center (`Z = 540 mm`), clearing `X = 167 mm` crossbar & `Z = 604 mm` top lens | Enclosure: Prototype · Eye `R19`: **Selected** |
| **Rat Binocular + Body** | Rat · Dual-Eye `R43` (`2×` eye cams) | `0.50–0.75 m` cube (`5×` AR0234, `2.8 mm` CS) | Paired dorsal tether trunk exits open roof center; widen rails to `600–750 mm` for extended rat foraging | Enclosure: Prototype · Eye `R43`: **Review Candidate** |
| **Rat Eye + World + Body** | Rat · Eye + World `W06` (`1×` eye + `1×` world cam) | `0.50–0.75 m` cube (`5×` AR0234, `2.8 mm` CS) | Captive `0.333 mm` dual-holder rig inside 5-cam volume; aligns egocentric world view with 3D body pose | Enclosure: Prototype · Eye `W06`: **Review Candidate** |

## Mechanical, Tether & Optical Integration

| Subsystem | Interface Specification & Engineering Notes |
| --- | --- |
| **Overhead Tether Clearance** | The 17-rail cube offsets the top camera crossbar to `X = 167 mm` (holding the overhead AR0234 dead-center at `Z_lens = 604 mm`), leaving the central roof plane (`Z = 540 mm`) open for a suspended dorsal eye-tracker tether or rotary commutator drop without blocking the 4 side cameras. |
| **IR vs. Visible Illumination** | Eye-tracker cameras use `850 nm` IR LEDs close to the cornea. Equip the 5 enclosure AR0234 body-tracking cameras with standard IR-cut filters (visible-band tracking with the `3×` cold-shoe LED packs) — or separate spectral bands — so head-mounted IR LEDs do not saturate body-tracking frames. |
| **Unified Cable Harness** | Dress all 5 enclosure USB3 leads along the 2020 rails via `8×` `R054` tight-throat clips down the back-left post into one host trunk, keeping the eye-tracker dorsal tether mechanically isolated above the arena. |
| **Time Synchronization** | Record body-tracking cameras and eye-tracker streams on a shared host clock (or hardware frame-trigger pulse into the AR0234 GPIO + eye camera capture timestamps) to align 3D head/body pose with pupil and gaze vectors. |

## Technical Figures

### Fig. 1 — Combined Eye + Body 3D System Workbench
- **Image:** `images/enclosure-hero.png`
- **Eye Image:** `images/eye-tracker-hero.png`
- **Caption:** Integrated 5-camera 2020 capture cube hosting a freely behaving rodent wearing a head-mounted eye tracker, with live rig swapping (`R19` / `R43` / `W06`), arena scaling (`0.50–0.75 m`), overhead tether clearance zone, and 5-camera overlap volume.

![Camera cube enclosure and head-mounted rodent eye tracker](images/enclosure-hero.png)

### Fig. 2 — Enclosure Envelope & Captive Dual-Camera Print Layout
- **Image:** `images/enclosure-ortho.png`
- **Layout Image:** `images/w06-print-layout.png`
- **Caption:** Orthographic envelope of the 500 mm clear capture cube (`~803 × 803 × 658 mm` outer span) paired with the captive print-in-place head-mounted rig layout.

![Enclosure multiview envelope](images/enclosure-ortho.png)

## Additive Bill of Materials (Body Cube + Eye Tracker + Integration)

| Module | Key Printed Parts (Included in `stls/`) | Purchased / COTS Hardware | Reference Guide |
| --- | --- | --- | --- |
| **1. Body Tracking Cube** | `8×` 3-way corners, `8×` outer caps, `4×` `R057` midrail corners, `2×` `R060` wraps, `5×` `R061` arms & jaws, `3×` `R053` shoes & open clips, `8×` `R054` cable clips (`stls/enclosure/`) | `17×` `500 mm` 2020 extrusions, `78×` M5×8 + T-nuts, `28×` M2.5×25 + `38×` M2.5 nuts, `5×` AR0234 cameras + ball heads, `3×` LED packs | `freemocap-camera-cube-enclosure` |
| **2a. Eye Tracker — Mouse `R19`** | Carrier + captive holder (`2` shells), PCB cap, sensor clip, contoured/uncut baseplate, skull reference, M4 wrench (`stls/eye-tracker-r19/`) | `1×` Pupil Core eye camera, `2×` M2×3 brass inserts, `2×` M2×4 set screws, dental cement | `freemocap-rodent-eye-tracker` |
| **2b. Eye Tracker — Rat `R43`** | Carrier + `2×` captive holders (`3` shells), L/R sensor clips, rat baseplate (`stls/eye-tracker-r43/`) | `2×` Pupil Core eye cameras, dental cement | `freemocap-rodent-eye-tracker` |
| **2c. Eye Tracker — Rat `W06`** | Carrier + captive eye & world holders (`3` shells, `0.333 mm` gap), eye & world clips, rat baseplate (`stls/eye-tracker-w06/`) | `1×` Pupil Core eye camera + `1×` world camera, dental cement | `freemocap-rodent-eye-tracker` |
| **3. System Integration** | Uses existing open top 2020 perimeter & `X = 167 mm` offset crossbar geometry | Overhead tether strain-relief / rotary slip-ring commutator (optional), powered USB3 host hub, IR-cut filters on body cameras | This guide |

*Note:* All STL packs included in `stls/` are hash-verified copies of the canonical modular product releases so this package can be shared and printed standalone.

## Assembly, Calibration & Verification Notes

- **Build modularly, verify independently:** Assemble and test-focus the 5-camera capture cube with a ChArUco board first, and pre-aim/focus the head-mounted eye tracker on its printed skull reference model before combining them in the arena.
- **Keep captive joints free of supports:** Print all enclosure parts in PETG/PLA+ (`0.2 mm` layers, 4 perimeters); print head-mounted carriers in SLS PA12 Nylon (recommended) or careful test FDM keeping supports out of the `0.333 mm` ball-and-socket gaps.
- **Validation status:** Individual enclosure CAD checks (`0.000 mm³` interference) and eye-tracker geometry checks pass; physical batch print fit of the cube and combined tethered live-animal operation remain to be bench-verified together.
