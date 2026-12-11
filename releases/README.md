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
| **[FreeMoCap Rodent Eye Tracker (Unified Guide)](eye-tracker/freemocap-rodent-eye-tracker/freemocap-rodent-eye-tracker.md)** | Mouse & Rat · All 3 Variants (`R19`, `R43`, `W06`) | **Selected** (`R19`) + **Review candidates** (`R43`, `W06`); geometry passed | Standalone Three.js PBR HTML (`v2`) with swappable rigs, Mouse/Rat anatomy, swappable Pupil Core `R08` & OV9281 `R11` camera modules, 3-page PDF, MD, Sample Data, 17 STLs, and [`freemocap-rodent-eye-tracker.zip`](eye-tracker/freemocap-rodent-eye-tracker.zip) |
| **[Monocular Rodent Eye Tracker Pack](eye-tracker/freemocap-monocular-rodent-eye-tracker/freemocap-monocular-rodent-eye-tracker.md)** | Mouse · Monocular (`R19`) | **Selected** (`ET-MOUSE-RAISED-TARGET-R19`); geometry passed, physical fit partial | Single-variant HTML (`v1`), 3-page PDF, MD, 6 studio figures, sample videos, 7 STLs, and [`freemocap-monocular-rodent-eye-tracker.zip`](eye-tracker/freemocap-monocular-rodent-eye-tracker.zip) |
| **[Binocular Rodent Eye Tracker Pack (Dual-Eye)](eye-tracker/freemocap-binocular-rodent-eye-tracker/freemocap-binocular-rodent-eye-tracker.md)** | Rat · Dual-Eye (`R43`) | **Review candidate** (`ET-RAT-LOWERED-CAMERAS-R43`); geometry & mesh checks passed, physical fit untested | Hash-verified captive print-in-place STL pack (3-shell carrier + dual holders, clips, baseplate) and `validation.json` |
| **[Eye + World Rodent Eye Tracker Pack](eye-tracker/freemocap-eye-world-rodent-eye-tracker/freemocap-eye-world-rodent-eye-tracker.md)** | Rat · Eye + World (`W06`) | **Review candidate** (`ET-RAT-EYE-WORLD-PRINT-W06`); geometry & 0.333 mm clearance checks passed, physical fit untested | Hash-verified corrected captive print-in-place STL pack (3-shell carrier + eye/world holders, clips, baseplate), layout preview, and validation reports |

## Body Tracking (Multi-Camera Capture Enclosure)

| Product | Configuration | Selection / Validation | Guide & Deliverables |
| --- | --- | --- | --- |
| **[FreeMoCap Camera Cube Enclosure](enclosure/freemocap-camera-cube-enclosure/freemocap-camera-cube-enclosure.md)** | 5-Camera 17-Rail 2020 Cube (`500 mm` clear interior) | **Prototype** (`0.000 mm³` CAD interference across 14 checks); physical batch print fit pending first test corner/saddle | Standalone Three.js PBR HTML (`v2`) with live capture-volume, focal-length, and camera POV workbench, 3-page PDF, MD, 6 studio figures, 9 STLs, and [`freemocap-camera-cube-enclosure.zip`](enclosure/freemocap-camera-cube-enclosure.zip) |

## Integrated Systems ("Both" — Eye + Body)

Planned next phase after unifying the shared Product Guide engine across the
four individual releases above: an integrated Eye + Body system explorer showing
the tethered head-mounted eye trackers inside the 5-camera capture cube,
including overhead tether routing, optical/IR coexistence, and additive BOMs.
