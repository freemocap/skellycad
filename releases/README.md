# Product Releases & Hardware Guides

Curated, external-facing FreeMoCap hardware release packages intended for
printing, review, and distribution outside the editable engineering tree. Each
release folder carries a `manifest.json` linking it to its exact source project,
checkpoint hash, and validation status.

> **Repository boundary:** Active engineering sources, studies, and utility
> fixtures live in [`designs/`](../designs/) (see the
> [Hardware Catalog](../docs/catalog.md)). Historical anatomy display prints,
> superseded test kits, and legacy releases live in
> [`archive/`](../archive/README.md).

## Eye Tracking (Head-Mounted Rodent Eye Trackers)

| Product | Species & Variant | Selection / Validation | Guide & Deliverables |
| --- | --- | --- | --- |
| **[FreeMoCap Monocular Rodent Eye Tracker](eye-tracker/freemocap-monocular-rodent-eye-tracker/freemocap-monocular-rodent-eye-tracker.md)** | Mouse · Monocular (`R19`) | **Selected** (`ET-MOUSE-RAISED-TARGET-R19`); geometry passed, physical fit partial | Standalone interactive HTML (2-panel 3D hero, attach/detach kinematics, split orientation & lens focus with simulated camera views, 7-STL inspector), 3-page PDF, MD, 6 studio figures, sample videos, 7 STLs, and [`freemocap-monocular-rodent-eye-tracker.zip`](eye-tracker/freemocap-monocular-rodent-eye-tracker.zip) |
| **[Binocular Rodent Eye Tracker Pack (Dual-Eye)](eye-tracker/freemocap-binocular-rodent-eye-tracker/freemocap-binocular-rodent-eye-tracker.md)** | Rat · Dual-Eye (`R43`) | **Review candidate** (`ET-RAT-LOWERED-CAMERAS-R43`); geometry & mesh checks passed, physical fit untested | Hash-verified captive print-in-place STL pack (3-shell carrier + dual holders, clips, baseplate) and `validation.json` |
| **[Eye + World Rodent Eye Tracker Pack](eye-tracker/freemocap-eye-world-rodent-eye-tracker/freemocap-eye-world-rodent-eye-tracker.md)** | Rat · Eye + World (`W06`) | **Review candidate** (`ET-RAT-EYE-WORLD-PRINT-W06`); geometry & 0.333 mm clearance checks passed, physical fit untested | Hash-verified corrected captive print-in-place STL pack (3-shell carrier + eye/world holders, clips, baseplate), layout preview, and validation reports |

## Body Tracking (Multi-Camera Capture Enclosure)

| Product | Configuration | Selection / Validation | Guide & Deliverables |
| --- | --- | --- | --- |
| **[FreeMoCap Camera Cube Enclosure](enclosure/freemocap-camera-cube-enclosure/freemocap-camera-cube-enclosure.md)** | 5-Camera 17-Rail `80/20 20-2020` Cube (`500 mm` clear interior; PETG + 95A TPU `R074` corners + `R075` mid-rail & crossbar) | **Prototype** (`0.000 mm³` unified 17-rail CAD interference); full physical batch print fit pending trial prints | Standalone Three.js PBR HTML with live capture-volume, focal-length, camera POV workbench, and multi-material 2-color STL inspector, 3-page PDF, MD, 6 studio figures, 13 STLs + 4 Snapmaker U1 `.3mf` projects (`1×` core kit, `8`-plate full build, plus `R074`/`R075` trial plates), and [`freemocap-camera-cube-enclosure.zip`](enclosure/freemocap-camera-cube-enclosure.zip) |
