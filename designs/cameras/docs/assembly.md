# Camera Modules — Usage and Development Guide

## 1. Using the selected Pupil Core R08 mock-up in CAD

For all new eye-tracker mechanical designs and mock-ups, load the selected
`CAMERA-DUMMY-R08` model programmatically through `shared.camera.add_camera` so
asset SHA-256 hashes and the optical datum travel together:

- **Selection manifest:** [pupil-core-eye/active-model.json](../pupil-core-eye/active-model.json)
- **Module documentation:** [pupil-core-eye/README.md](../pupil-core-eye/README.md)

## 2. Custom OV9281 camera electronics (draft — not yet fabricated)

Active custom camera work lives under [ov9281/](../ov9281/README.md) in two
variants:

- `ov9281/variants/slim-flex/` — R11 slim-flex candidate (KiCad + mechanics + ESP-IDF firmware draft)
- `ov9281/variants/three-board/` — E01 connected three-board draft architecture

ERC/DRC and mechanical clearance checks do **not** demonstrate a working
camera or fabricator qualification. Follow [docs/kicad-integration.md](../../../docs/kicad-integration.md)
before changing board contracts.

## 3. Archived camera lines

Earlier superseded camera paths have been preserved without deletion under
[archive/designs/](../../../archive/designs/):

- [archive/designs/pupil-core-eye-inherited/](../../../archive/designs/pupil-core-eye-inherited/README.md) — historical approximate fit envelope (resolved automatically for legacy replay via `shared.paths`)
- [archive/designs/og0tc/](../../../archive/designs/og0tc/README.md) — superseded OG0TC/OC0TC direction
