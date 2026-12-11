# Multi-Species Head-Mounted Eye Trackers

Open-source head-mounted eye-tracker hardware, species anatomy workflows, and
shared FreeCAD targeting/mounting modules.

![Monocular mouse eye tracker assembled](docs/images/hero.png)

## Species and variants

| Species | Current scope | Entry point |
| --- | --- | --- |
| **Mouse** | Monocular; **selected complete R19 assembly**, R23 anatomy/print derivative, and illustrated Product Guide | [mouse/README.md](mouse/README.md) |
| **Rat** | Historical monocular selection, binocular R43 review candidate, eye + world W06 review candidate & corrected trial print pack | [rat/README.md](rat/README.md) |
| **Marmoset** | Reference anatomy and skull print derivatives; no complete assembly selected | [marmoset/README.md](marmoset/README.md) |
| **Human** | Placeholder; no complete assembly selected | [human/README.md](human/README.md) |

## Quick links

- **Shared assembly, mount & targeting library:** [shared/README.md](shared/README.md)
- **Camera catalog (Pupil Core R08 & OV9281):** [designs/cameras/README.md](../cameras/README.md)
- **Mouse Monocular Product Guide & STLs:** [freemocap-monocular-rodent-eye-tracker](../../releases/eye-tracker/freemocap-monocular-rodent-eye-tracker/freemocap-monocular-rodent-eye-tracker.md)
- **Rat Binocular (Dual-Eye R43) Print Pack:** [freemocap-binocular-rodent-eye-tracker](../../releases/eye-tracker/freemocap-binocular-rodent-eye-tracker/freemocap-binocular-rodent-eye-tracker.md)
- **Rat Eye + World (W06) Print Pack:** [freemocap-eye-world-rodent-eye-tracker](../../releases/eye-tracker/freemocap-eye-world-rodent-eye-tracker/freemocap-eye-world-rodent-eye-tracker.md)
- **Bill of Materials (mouse monocular reference):** [BOM.csv](BOM.csv)
- **Assembly & selection guide:** [docs/assembly.md](docs/assembly.md)
- **Cross-species studies (`r001`–`r020`):** [studies/README.md](studies/README.md)
- **Workflow guides:** [OSHWA standard](../../docs/oshwa-standard.md) · [Targeting workflow](../../docs/eye-tracker-targeting.md) · [Species anatomy](../../docs/species-anatomy-workflow.md)

## Licensing and open boundary

Original hardware mounts, baseplates, carriers, and clips are licensed under
`CERN-OHL-S-2.0`, targeting/build code under `AGPL-3.0-or-later`, and
documentation under `CC-BY-SA-4.0` (see root [LICENSE](../../LICENSE)). The
Pupil Labs eye camera is commercial mating hardware. Reference anatomical
atlases retain their original third-party licenses under `<species>/references/`
and any `CC BY-NC-SA` dataset is strictly excluded from OSHWA hardware exports.
