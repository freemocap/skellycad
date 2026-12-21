# SkellyCAD Hardware Catalog

Generated automatically from `designs/*/project.json` by `python -B tools/catalog.py --write`.
Do not edit by hand; update the owning `project.json` and regenerate.

## Active Open-Source Hardware Projects

| Project | Status | OSHWA Tier | Hardware License | Selected | Review Candidate | Studies | Entry |
| --- | --- | --- | --- | --- | --- | ---: | --- |
| **Eye-Tracker Camera Modules & Custom OV9281 Electronics** | `multi-variant` | draft | `CERN-OHL-S-2.0` | `pupil-core-eye:CAMERA-DUMMY-R08` | `ov9281/slim-flex:r011, ov9281/three-board:e001` | 0 | [README](../designs/cameras/README.md) |
| **ChArUco Board Edge Frame** | `prototype` | ready | `CERN-OHL-S-2.0` | `none` | `r004` | 0 | [README](../designs/charuco-frame/README.md) |
| **Capture Enclosure Hardware** | `prototype` | ready | `CERN-OHL-S-2.0` | `none` | `cube-17rail-multimaterial (R074 / R075 / R061 / R053 / R054) + optional R001` | 74 | [README](../designs/enclosure/README.md) |
| **Multi-Species Head-Mounted Eye Trackers** | `multi-variant` | ready | `CERN-OHL-S-2.0` | `mouse/monocular:r019` | `rat/binocular:r043, rat/eye-world:w006` | 20 | [README](../designs/eye-tracker/README.md) |
| **Gearbox Zoo — 4-in-1 Print-in-Place Sampler** | `prototype` | ready | `CERN-OHL-S-2.0` | `none` | `r001` | 0 | [README](../designs/gearbox-zoo/README.md) |
| **Notebook Corner Stay** | `prototype` | ready | `CERN-OHL-S-2.0` | `none` | `r007` | 0 | [README](../designs/notebook-corner-stay/README.md) |
| **Printed Skull Display Stands** | `prototype` | ready | `CERN-OHL-S-2.0` | `none` | `r008` | 0 | [README](../designs/skull-stands/README.md) |

## Validation & OSHWA Deliverable Matrix

| Project | Geometry | Electrical | Physical Fit | BOM | Assembly Guide | Exports |
| --- | --- | --- | --- | --- | --- | --- |
| `cameras` | `passed` | `partial` | `untested` | [BOM.csv](../designs/cameras/BOM.csv) | [Guide](../designs/cameras/docs/assembly.md) | [Exports](../designs/cameras/pupil-core-eye/checkpoints/CAMERA-DUMMY-R08) |
| `charuco-frame` | `passed` | `not-applicable` | `untested` | [BOM.csv](../designs/charuco-frame/BOM.csv) | [Guide](../designs/charuco-frame/docs/assembly.md) | [Exports](../designs/charuco-frame/exports) |
| `enclosure` | `passed` | `not-applicable` | `untested` | [BOM.csv](../designs/enclosure/BOM.csv) | [Guide](../designs/enclosure/docs/assembly.md) | [Exports](../designs/enclosure/exports) |
| `eye-tracker` | `passed` | `not-applicable` | `partial` | [BOM.csv](../designs/eye-tracker/BOM.csv) | [Guide](../designs/eye-tracker/docs/assembly.md) | [Exports](../releases/eye-tracker/freemocap-monocular-rodent-eye-tracker/stls) |
| `gearbox-zoo` | `passed` | `not-applicable` | `untested` | [BOM.csv](../designs/gearbox-zoo/BOM.csv) | [Guide](../designs/gearbox-zoo/docs/assembly.md) | [Exports](../designs/gearbox-zoo/exports) |
| `notebook-corner-stay` | `passed` | `not-applicable` | `partial` | [BOM.csv](../designs/notebook-corner-stay/BOM.csv) | [Guide](../designs/notebook-corner-stay/docs/assembly.md) | [Exports](../designs/notebook-corner-stay/exports) |
| `skull-stands` | `passed` | `not-applicable` | `untested` | [BOM.csv](../designs/skull-stands/BOM.csv) | [Guide](../designs/skull-stands/docs/assembly.md) | [Exports](../designs/skull-stands/exports) |

## Non-Hardware Collections

- **Portable release packets:** [releases/README.md](../releases/README.md)
- **Learning courses (CAD & KiCad Foundations):** [learning/README.md](../learning/README.md)
- **Preserved historical archive & migration records:** [archive/README.md](../archive/README.md)
