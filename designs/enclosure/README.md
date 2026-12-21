# Capture Enclosure Hardware

Modular 17-rail 5-camera `80/20 20-2020` aluminum-extrusion capture cube with
multi-material **PETG + 95A TPU** structural joints (`R074` snapping corners,
`R075` sliding mid-rail corners and crossbar wraps), hinged `R061` camera rail
saddles, `R053`/`R054` cold-shoe and cable clips, and multi-camera optical
layout studies.

![R061 wide-arm rail saddle assemblies](docs/images/hero.png)

## Status

- **Selected complete assembly:** None (active prototyping; physical batch fit pending trial prints)
- **Current release package:** **[FreeMoCap Camera Cube Enclosure Product Guide](../../releases/enclosure/freemocap-camera-cube-enclosure/freemocap-camera-cube-enclosure.md)** (17-rail 5-camera cube: `R074` PETG + 95A TPU snapping inner/outer 3-way corners, `R075` PETG + 95A TPU sliding mid-rail corners & crossbar double-T wraps, `R061` standard rail saddles, `R053` snap-on cold shoes + open-loop clips, `R054` tight cable clips)
- **Optional accessory:** `R001` 95A TPU cane-tip 2020 end stopper (in [exports/](exports/))
- **Validation:** Unified 17-rail `R074 + R075` cube verified at `0.000 mm³` CAD interference against official `80/20 20-2020` and `75-3581` STEP models; comparative FEA **passed** on studied parts; full physical batch fit and bench load tests **untested**

## Part families

Each hardware family owns its own revision sequence so part numbers never
collide across unrelated components:

| Family | Scope | Latest study | Index |
| --- | --- | --- | --- |
| **Corner joints** | Multi-material PETG + 95A TPU 3-way corners (`R074`), sliding mid-rail corners & crossbar double-T wraps (`R075`), and historical studies | `r075-multimaterial-midrail-crossbar` | [corner-joints/README.md](corner-joints/README.md) |
| **Rail saddle** | Hinged 2020 rail saddles, cold-shoe extenders, integral arms, FEA studies (30 studies, incl. worked FEA R028) | `r061-wide-arm-pair` | [rail-saddle/README.md](rail-saddle/README.md) |
| **Hangers & clips** | Cold-shoe hangers, twist-in hangers, cable channels and rail cable clips (11 studies) | `r054-cable-clip` | [hangers-clips/README.md](hangers-clips/README.md) |
| **End stoppers** | Slip-on TPU cane-tip bumper boots and fit-check rings for 2020 rail ends (1 study) | `r001-tpu-cane-stopper` | [end-stoppers/README.md](end-stoppers/README.md) |
| **Frame** | 500 mm stock frame and half-height midrail architecture (2 studies) | `r010-midrail-frame` | [frame/README.md](frame/README.md) |
| **Optics** | Five-camera AR0234 FOV and side-midpoint placement studies (2 studies) | `r008-ar0234-midpoints` | [optics/README.md](optics/README.md) |

## Quick links

- **Snapmaker U1 multi-plate project packs (all 9 core parts):** [plate layout overview](docs/images/enclosure-u1-print-packs.png) · [1× core sample kit (2 plates, 9 parts)](exports/enclosure-core-single-copy-u1.3mf) · [complete full enclosure (8 plates, 46 parts)](exports/enclosure-full-build-u1.3mf)
- **Current manufacturing & Snapmaker U1 exports (`R074`, `R075`, `R061`, `R001`):** [exports/](exports/) (native `.FCStd`, `.3mf`, `.step`, and printable `.stl` files)
- **R074 PETG + 95A TPU snapping inner/outer 3-way corners:** [overview](docs/images/r074-tnut-cradle-corners.png) · [Snapmaker U1 .3mf](exports/r074-enclosure-tnut-cradle-corners-u1.3mf)
- **R075 PETG + 95A TPU sliding mid-rail corner & crossbar double-T wrap:** [overview](docs/images/r075-midrail-crossbar.png) · [Snapmaker U1 .3mf](exports/r075-enclosure-midrail-crossbar-u1.3mf)
- **R001 TPU end stopper renders:** [hero](docs/images/r001-tpu-end-stopper-hero.png) · [both ends assembled](docs/images/r001-tpu-end-stopper-assembled.png) · [cross-sections](docs/images/r001-tpu-end-stopper-sections.png)
- **Bill of Materials:** [BOM.csv](BOM.csv)
- **Build & assembly guide:** [docs/assembly.md](docs/assembly.md)
- **Early history (R001–R006, incl. withdrawn R006):** [history/README.md](history/README.md)

## Licensing and open boundary

Hardware designs and exports are licensed under `CERN-OHL-S-2.0`, scripts under
`AGPL-3.0-or-later`, and documentation under `CC-BY-SA-4.0`
(see root [LICENSE](../../LICENSE)). 2020 aluminum extrusion stock, fasteners,
and AR0234 cameras are COTS mating hardware.
