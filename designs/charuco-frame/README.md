# ChArUco Board Edge Frame

Current physical fit-test candidate: **R004** (tight `5.4 × 5.5 mm` flush trim, single-axis corner assembly, stout tapered flute tongues, and **slim 1.4 mm flat support-free push-through side tacks**). No complete assembly is selected yet; physical fit remains untested pending the R004 print trial.

- **R004 Test-Print Kit (print-ready STLs + guide):** [releases/charuco-frame/r004-test-kit/README.md](../../releases/charuco-frame/r004-test-kit/README.md)
- **R004 FreeCAD review assembly:** [charuco-frame-r004-test-kit.FCStd](../../generated/charuco-frame/r004/charuco-frame-r004-test-kit.FCStd) · [Preview sheet](../../generated/charuco-frame/r004/charuco-frame-r004-preview.png) · [Validation](../../generated/charuco-frame/r004/validation.json)
- **Source scripts:** [build_r004.py](src/build_r004.py) · [preview_r004.py](src/preview_r004.py)

## R004 change from R003

- **Slim flat side tack:** Replaced the chunky `4.5 × 2.1 mm` R003 pin (`6.5 × 3.9 mm` head) with a uniform **`1.4 mm` thick × `2.35 mm` wide** flat micro-blade tack tapering to a **`0.40 × 0.50 mm` chisel tip** with a flush `4.2 × 1.4 mm` T-head. Prints 100% flat and support-free, leaves `0.9 mm` clearance per side inside the `3.2 mm` Coroplast cavity, and leaves `1.85 mm` solid PETG above and below the rail tack slots.

---

## Preserved earlier revisions

- **R003 (superseded — bulky side pin):** [charuco-frame-r003-test-kit.FCStd](../../generated/charuco-frame/r003/charuco-frame-r003-test-kit.FCStd) · [Preview](../../generated/charuco-frame/r003/charuco-frame-r003-preview.png) · [build_r003.py](src/build_r003.py)
- **R002 (superseded — oversized trim, thin fingers, dual-axis corner conflict):** [charuco-frame-r002-test-kit.FCStd](../../generated/charuco-frame/r002/charuco-frame-r002-test-kit.FCStd) · [Preview](../../generated/charuco-frame/r002/charuco-frame-r002-preview.png) · [build_r002.py](src/build_r002.py)
- **R001 (superseded — 8.2 mm U-channel lip covered edge-to-edge art):** [charuco-frame-r001.FCStd](../../generated/charuco-frame/r001/charuco-frame-r001.FCStd) · [Preview](../../generated/charuco-frame/r001/charuco-frame-preview.png) · [build.py](src/build.py)
