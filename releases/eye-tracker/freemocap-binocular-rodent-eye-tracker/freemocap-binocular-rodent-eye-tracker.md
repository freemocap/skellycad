# FreeMoCap Binocular Rodent Eye Tracker (Dual-Eye, Rat R43)

> **Eyebrow:** FreeMoCap Hardware Documentation
> **Doc Type:** Review Print Pack (Product Guide Pending)
> **Units:** Millimeters (mm)
> **Selection Status:** Review Candidate (`ET-RAT-LOWERED-CAMERAS-R43`; physical fit untested)

Head-mounted dual-eye binocular pupil tracker for freely behaving rats, built around two Pupil Core eye camera modules lowered 3 mm on dual planar rear supports with captive print-in-place ball-joint holders.

> **Status note:** This release contains the hash-verified `R43` captive print-in-place STL pack promoted from the `ET-RAT-LOWERED-CAMERAS-R43` checkpoint. Full illustrated interactive 3D HTML/PDF Product Guide figures will be added on the shared guide engine. Static mesh checks pass; physical print release, strength, and animal fit remain untested.

## Source & Validation

| Parameter | Value |
| --- | --- |
| Source checkpoint | `designs/eye-tracker/rat/variants/binocular/checkpoints/r043-lowered-cameras/ET-RAT-LOWERED-CAMERAS-R43.FCStd` |
| Checkpoint SHA-256 | `25a7167c54f47cdbb681aa3eefd4388bed8fd0cb812d4e657177873d73a17447` |
| Layout bounds (L × W × H) | `101.1 × 37.9 × 20.9 mm` (arms-flat print layout, rigid transform only) |
| Camera modules (2×) | Pupil Labs Core eye camera modules (left eye + right eye; COTS mating hardware) |
| Validation | Geometry & mesh closure/self-intersection **passed** (`validation.json`); physical fit & joint strength **untested** |

## Included STL Files

| # | Component | File | Shells | Print Notes |
| --- | --- | --- | ---: | --- |
| 1 | Carrier + Two Captive Holders | `stls/RAT-R43-carrier-and-two-holders.stl` | 3 | **Keep locked together:** carrier and both ball-joint holders print in place in their shared pose. |
| 2 | Combined Plate (Carrier + Holders + Clips) | `stls/RAT-R43-carrier-holders-and-clips.stl` | 5 | Complete print-in-place carrier/holders plus both sensor clips lying flat on bed. |
| 3 | Left Sensor Clip | `stls/RAT-R43-leftclip.stl` | 1 | Flat on bed; snap-fit clip for left eye sensor PCB. |
| 4 | Right Sensor Clip | `stls/RAT-R43-rightclip.stl` | 1 | Flat on bed; snap-fit clip for right eye sensor PCB. |
| 5 | Skull Baseplate (Separate) | `stls/RAT-R43-separate-baseplate.stl` | 1 | Separate skull-mount baseplate for dental-cement fixation. |

*Note:* Do not import individual clips alongside `RAT-R43-carrier-holders-and-clips.stl` unless you want duplicates. Electronics, flex ribbons, and skull anatomy are excluded from the printable STL pack.

## 3D Printing Notes

- **Keep captive holders together:** `RAT-R43-carrier-and-two-holders.stl` intentionally contains 3 separate closed shells (carrier + left holder + right holder) positioned inside their sockets. Import as one object/assembly at **100% scale in millimeters**; do not split, auto-arrange, or Boolean-union the balls into the sockets.
- **Supports & clearance:** Enable supports where arm overhangs require them, but keep supports out of the ball-and-socket joint gaps so both holders can articulate after printing.
- **Production vs. test prints:** SLS PA12 Nylon is recommended for joint clearance and retention; test prints in FDM PLA or resin require careful support removal around the sockets and arms.
