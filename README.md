# SkellyCAD

Open-source CAD, head-mounted eye-tracker hardware, camera electronics, and
modular capture fixtures organized to [OSHWA Best Practices for Open Source Hardware 1.0](docs/oshwa-standard.md)
[@oshwaSharingPractices; @oshwaDefinition10].

## Active open-source hardware projects

Browse the auto-generated cross-project matrix in **[docs/catalog.md](docs/catalog.md)**,
or jump directly into an active hardware project below:

| Project | Summary | Status | Start here |
| --- | --- | --- | --- |
| **Eye trackers** | Multi-species head-mounted rigs (mouse R19 selected, rat R43/W06 review, marmoset, human) | `multi-variant` | [designs/eye-tracker/README.md](designs/eye-tracker/README.md) |
| **Capture enclosure** | Modular 2020 extrusion frame, rail saddles (R061), corner caps (R066), hangers & optics | `prototype` | [designs/enclosure/README.md](designs/enclosure/README.md) |
| **Camera modules** | Selected Pupil Core R08 mock-up + draft custom OV9281 camera electronics | `multi-variant` | [designs/cameras/README.md](designs/cameras/README.md) |
| **Skull display stands** | Weighted two-piece 3D-printable mouse and rat skull stands (R008) | `prototype` | [designs/skull-stands/README.md](designs/skull-stands/README.md) |
| **ChArUco board frame** | Flush printable edge trim, corner caps & flat side tacks for 4 mm Coroplast boards (R004) | `prototype` | [designs/charuco-frame/README.md](designs/charuco-frame/README.md) |
| **Gearbox Zoo** | 4-in-1 print-in-place robotics gearbox sampler (planetary, Wolfrom, cycloidal, harmonic) | `prototype` | [designs/gearbox-zoo/README.md](designs/gearbox-zoo/README.md) |
| **Notebook Corner Stay** | Connected 252 mm Semi-B5 double-corner edge bars (PETG ribbon + deeper-arched 4-layer TPU + 0.48 mm PLA spacers w/ baby pins, R007) | `prototype` | [designs/notebook-corner-stay/README.md](designs/notebook-corner-stay/README.md) |

## Releases, learning, and archive

- **Portable release packets:** [releases/README.md](releases/README.md)
- **Learning courses (CAD & KiCad Foundations):** [learning/README.md](learning/README.md)
- **Preserved archive (Mouse Hats, OG0TC, migration records, old proposals):** [archive/README.md](archive/README.md)

## Standards, tooling, and audit

- [OSHWA standard & repo layout](docs/oshwa-standard.md) · [Hardware catalog](docs/catalog.md) · [Development & FreeCAD setup](docs/development.md) · [CAD DFM & self-audit standard](docs/cad-dfm-standard.md) · [Version control](docs/version-control.md) · [Citations](CITATIONS.md)
- Run `python -B tools/audit.py` from the repository root to verify OSHWA compliance, links, revision uniqueness, checkpoint hashes, and citations.

## Licensing

SkellyCAD uses a multi-layer OSHWA license stack (see [LICENSE](LICENSE) and `LICENSES/`):
**`CERN-OHL-S-2.0`** for hardware designs and exports, **`AGPL-3.0-or-later`**
for software/scripts/firmware, and **`CC-BY-SA-4.0`** for documentation and
figures. Third-party reference assets retain their original licenses under
`references/`.
