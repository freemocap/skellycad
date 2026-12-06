# Capture Enclosure Hardware

Modular 2020 aluminum-extrusion capture frame, printed corner joints, hinged
camera rail saddles, cold-shoe hangers/clips, and multi-camera optical layout
studies.

![R061 wide-arm rail saddle assemblies](docs/images/hero.png)

## Status

- **Selected complete assembly:** None (active prototyping; no configuration qualified yet)
- **Current review candidates:** **R061** rail saddle (standard & compact drops) and **R066** 3 mm corner cap
- **Validation:** Geometry & comparative FEA checks **passed** on studied parts; physical print fit and bench load tests **untested**

## Part families

Each hardware family owns its own revision sequence so part numbers never
collide across unrelated components:

| Family | Scope | Latest study | Index |
| --- | --- | --- | --- |
| **Rail saddle** | Hinged 2020 rail saddles, cold-shoe extenders, integral arms, FEA studies (30 studies, incl. worked FEA R028) | `r061-wide-arm-pair` | [rail-saddle/README.md](rail-saddle/README.md) |
| **Corner joints** | Recessed cubes, four-tongue corners, midrail corners, wraparound T-plates, corner caps (19 studies) | `r066-3mm-corner-cap` | [corner-joints/README.md](corner-joints/README.md) |
| **Hangers & clips** | Cold-shoe hangers, twist-in hangers, cable channels and rail cable clips (11 studies) | `r054-cable-clip` | [hangers-clips/README.md](hangers-clips/README.md) |
| **Frame** | 500 mm stock frame and half-height midrail architecture (2 studies) | `r010-midrail-frame` | [frame/README.md](frame/README.md) |
| **Optics** | Five-camera AR0234 FOV and side-midpoint placement studies (2 studies) | `r008-ar0234-midpoints` | [optics/README.md](optics/README.md) |

## Quick links

- **Committed candidate exports (R061 & R066):** [exports/](exports/) (native `.FCStd` + printable `.stl` files)
- **R066 corner cap render:** [docs/images/r066-corner-cap.png](docs/images/r066-corner-cap.png)
- **Bill of Materials:** [BOM.csv](BOM.csv)
- **Build & assembly guide:** [docs/assembly.md](docs/assembly.md)
- **Early history (R001–R006, incl. withdrawn R006):** [history/README.md](history/README.md)

## Licensing and open boundary

Hardware designs and exports are licensed under `CERN-OHL-S-2.0`, scripts under
`AGPL-3.0-or-later`, and documentation under `CC-BY-SA-4.0`
(see root [LICENSE](../../LICENSE)). 2020 aluminum extrusion stock, fasteners,
and AR0234 cameras are COTS mating hardware.
