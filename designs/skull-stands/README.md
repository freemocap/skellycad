# Printed Skull Display Stands

Matching weighted two-piece display stands with lift-off cradles for printed
mouse and rat skulls (75 mm display height, underside nickel ballast pockets,
and an M2.5 captured-nut base joint).

![R008 skull stand pocket and section views](docs/images/hero.png)

## Status

- **Selected complete assembly:** None (pending physical print trial)
- **Current review candidate:** **R008** (4 mm seated base pocket, 12 mm base thickness, 0.25 mm pocket clearance, side-loading M2.5 nut slot)
- **Validation:** Geometry, clearance, and native `.FCStd` checks **passed**; slicing, physical fit, and joint strength **untested**

## Quick links

- **Editable parametric source:** [src/](src/) (`build.py`, `native.py`, `check_contacts.py`, `preview.py`)
- **Manufacturing & native exports (R008):** [exports/](exports/) (`mouse-base.stl`, `mouse-stem.stl`, `rat-base.stl`, `rat-stem.stl`, `nickel-pocket-cap.stl`, `mouse-skull-stand.FCStd`, `rat-skull-stand.FCStd`)
- **Archived print packets (R001–R008):** [archive/releases/skull-stands/r008/README.md](../../archive/releases/skull-stands/r008/README.md)
- **Bill of Materials:** [BOM.csv](BOM.csv)
- **Build & assembly guide:** [docs/assembly.md](docs/assembly.md)
- **Revision history (R001–R007):** [history/README.md](history/README.md)

## Licensing and open boundary

Hardware designs and exports are licensed under `CERN-OHL-S-2.0`, build scripts
under `AGPL-3.0-or-later`, and documentation under `CC-BY-SA-4.0`
(see root [LICENSE](../../LICENSE)). M2.5 fasteners and U.S. nickels are COTS
hardware. Reference mouse and rat skull meshes in [references/](references/)
are mating reference inputs governed by their retained licenses
([LICENSE-rat.txt](references/LICENSE-rat.txt)).
