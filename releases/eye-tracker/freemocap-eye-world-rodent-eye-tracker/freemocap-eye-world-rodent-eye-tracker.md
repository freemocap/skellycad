# FreeMoCap Eye + World Rodent Eye Tracker (Rat W06)

> **Eyebrow:** FreeMoCap Hardware Documentation
> **Doc Type:** Review Print Pack (Product Guide Pending)
> **Units:** Millimeters (mm)
> **Selection Status:** Review Candidate (`ET-RAT-EYE-WORLD-PRINT-W06`; physical fit untested)

Head-mounted dual-camera eye + world tracker for freely behaving rats combining one eye-facing pupil camera and one level forward-facing world camera on a single carrier with dual captive print-in-place ball-joint holders.

![RAT W06 print-in-place layout](images/print-layout.png)

> **Status note:** This release packages the corrected `W06` captive print-in-place trial STL pack (superseding the earlier detached-holder layout). Full illustrated interactive 3D HTML/PDF Product Guide figures will be added on the shared guide engine. Static mesh and clearance checks pass; physical joint release and animal fit remain untested.

## Source & Validation

| Parameter | Value |
| --- | --- |
| Source checkpoint | `designs/eye-tracker/rat/variants/eye-world/checkpoints/w006-eye-world-print/RAT-eye-world-W06.FCStd` |
| Checkpoint SHA-256 | `9399f230558d20e3428f8529b61012c8c0f68f68749f43084593f68a9f06435f` |
| Layout bounds (L × W × H) | `50.7 × 84.3 × 30.0 mm` (single rigid print-layout transform) |
| Ball-socket joint clearance | `0.333 mm` on both eye and world holders (`0.0 mm³` overlap) |
| Camera modules (2×) | 1× Pupil Core eye camera + 1× forward-facing Pupil Core world camera (COTS mating hardware) |
| Validation | Geometry, watertightness, shell-count & independent checks **passed** (`print-validation.json`, `independent-validation.json`); physical fit **untested** |

## Included STL Files

| # | Component | File | Shells | Print Notes |
| --- | --- | --- | ---: | --- |
| 1 | Carrier + Captive Eye & World Holders | `stls/RAT-W06-PIP-carrier-with-captive-holders.stl` | 3 | **Keep locked together:** carrier and both ball-joint holders print in place inside their sockets. |
| 2 | Complete Hardware Plate | `stls/RAT-W06-PIP-all-hardware.stl` | 6 | Carrier + both captive holders + eye clip + world clip + baseplate. |
| 3 | Hardware Without Baseplate | `stls/RAT-W06-PIP-hardware-without-baseplate.stl` | 5 | Complete plate excluding the unchanged baseplate. |
| 4 | Eye Sensor Clip | `stls/RAT-W06-PIP-eye-clip.stl` | 1 | Flat on bed (`72.4 mm³`). |
| 5 | World Sensor Clip | `stls/RAT-W06-PIP-world-clip.stl` | 1 | Flat on bed (`72.4 mm³`). |
| 6 | Skull Baseplate | `stls/RAT-W06-PIP-baseplate.stl` | 1 | Separate skull-mount baseplate (`442.1 mm³`). |

*Note:* Do not import individual files alongside `RAT-W06-PIP-all-hardware.stl` unless you want duplicates. Electronics, flex ribbons, and skull anatomy are excluded from this print pack.

## 3D Printing Notes

- **Keep captive holders together:** `RAT-W06-PIP-carrier-with-captive-holders.stl` contains 3 separate closed shells in their assembled print-in-place pose with `0.333 mm` joint gaps. Import as one object/assembly at **100% scale in millimeters**; do not split, auto-arrange, or Boolean-union the balls into the sockets.
- **Supports & clearance:** Enable supports where arm overhangs require them, but exclude supports from inside both `0.333 mm` ball-and-socket gaps so the joints can release.
- **Production vs. test prints:** SLS PA12 Nylon is recommended for joint clearance and retention; inspect sliced joint clearances carefully before printing.
