# Camera Modules and Custom Camera Electronics

Active camera mechanical reference models and open-hardware OV9281 camera
development.

![OV9281 R11 slim-flex bent isometric render](docs/images/hero.png)

## Active camera modules

| Camera | Status | Entry point |
| --- | --- | --- |
| **Pupil Core eye (R08)** | **Selected** complete measured mock-up (`CAMERA-DUMMY-R08`) with optical datum | [pupil-core-eye/README.md](pupil-core-eye/README.md) |
| **OV9281** | **Draft** custom camera electronics, mechanics & firmware (`slim-flex` R11 & `three-board` E01); no fabricated working camera yet | [ov9281/README.md](ov9281/README.md) |

## Archived camera references

- [Inherited Pupil fit profile](../../archive/designs/pupil-core-eye-inherited/README.md) — historical approximate envelope retained for legacy R10/rat checkpoint replay.
- [OG0TC / OC0TC](../../archive/designs/og0tc/README.md) — preserved earlier direction superseded by OV9281.

## Quick links

- **Usage & electronics workflow:** [docs/assembly.md](docs/assembly.md) · [KiCad integration](../../docs/kicad-integration.md)
- **Summary BOM:** [BOM.csv](BOM.csv)
- **Loader API:** Use `shared.camera.add_camera` for new Pupil Core geometry so asset hashes and the optical datum remain verified together.

## Licensing and open boundary

Original CAD, KiCad schematics/layouts, and enclosures are licensed under
`CERN-OHL-S-2.0`, firmware and scripts under `AGPL-3.0-or-later`, and
documentation under `CC-BY-SA-4.0` (see root [LICENSE](../../LICENSE)).
Commercial ICs, the Pupil Labs camera, and vendor footprint libraries in
`ov9281/references/` retain their respective licenses.
