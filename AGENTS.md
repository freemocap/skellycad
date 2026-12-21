# SkellyCAD Agent Operating Guide

Follow this guide for all hardware design, CAD automation, documentation, and
repository maintenance in SkellyCAD. The canonical layout, OSHWA compliance
contract, and audit rubric live in [docs/oshwa-standard.md](docs/oshwa-standard.md).

## 1. Repository map

Keep active open-source hardware, releases, courses, archives, and scratch runs
strictly separate:

| Path | Purpose | Rules |
| --- | --- | --- |
| `designs/` | Active OSHWA hardware projects only | Every project requires `project.json`, `README.md`, `BOM.csv`, committed `exports/`, and `docs/assembly.md`. |
| `releases/` | Curated portable release packets | Index every release folder in [releases/README.md](releases/README.md). Keep matched parts together. |
| `learning/` | Courses (`cad-foundations/`, `kicad-foundations/`) | Keep educational exercises out of `designs/`. |
| `archive/` | Preserved legacy designs, 10 GB migration archives, superseded proposals, one-off scripts, attachments | Zero deletion: move retired work here with an index entry in [archive/README.md](archive/README.md). |
| `docs/` | Living engineering guides and generated [catalog.md](docs/catalog.md) | No binary ZIP archives or stale proposals. |
| `tools/` | Maintained auditor, catalog, scaffolder, CAD, and replay tooling | Keep one-off scripts out of core `tools/cad/`. |
| `generated/` | Disposable local runs, verification reports, and recovery files | Gitignored. **Never link into `generated/` from committed Markdown or `project.json`.** |
| `old-cad-playground/` | Untouched pre-migration import source | Ignored; leave untouched until the user removes it. |

## 2. OSHWA hardware standard and licensing

SkellyCAD follows OSHWA Best Practices for Open Source Hardware 1.0
([docs/oshwa-standard.md](docs/oshwa-standard.md)) with a three-layer license
stack declared in [LICENSE](LICENSE):

- **Hardware designs & exports:** `CERN-OHL-S-2.0` (`LICENSES/CERN-OHL-S-2.0.txt`)
- **Software, build scripts & firmware:** `AGPL-3.0-or-later` (`LICENSES/AGPL-3.0-or-later.txt`)
- **Documentation, BOMs & figures:** `CC-BY-SA-4.0` (`LICENSES/CC-BY-SA-4.0.txt`)

Third-party reference assets (especially any `CC BY-NC-SA` anatomical atlas)
stay inside `references/` with their original license and are excluded from
OSHWA hardware exports. Always disclose COTS and mating components in
`project.json`.

## 3. Starting and finishing work

1. **Choose the owner first.** Read [docs/catalog.md](docs/catalog.md) and the
   owning project's `README.md` and `project.json`.
2. **Use the scaffolder for new work.** Run
   `python -B tools/new_project.py project <slug> --name "<Title>"` for a new
   hardware project, or `python -B tools/new_project.py study <owner> --slug <slug>`
   to allocate the next unique `rNNN` study ID without collisions.
3. **Keep `src/` and `README.md` clean.** Edit active code in `src/` (using
   Git history for routine changes); move superseded revision scripts and long
   changelogs into `history/`. Put working runs in `generated/`.
4. **Promote deliverables before linking them.** Commit hero previews in
   `docs/images/` and current manufacturing/exchange exports in `exports/`
   before linking them from `README.md` or `project.json`.
5. **Audit before handoff.** Update `docs/catalog.md` and run the living
   auditor and tests from the repository root:

```powershell
python -B tools/catalog.py --write
python -B tools/audit.py
python -B -m unittest discover -s tools -p "test_*.py" -v
```

## 4. FreeCAD and CAD engineering rules

Before CAD setup, builds, exports, or desktop review, read
[docs/development.md](docs/development.md) and
[docs/cad-dfm-standard.md](docs/cad-dfm-standard.md) (or load
`.agents/skills/cad-dfm-review/SKILL.md`).

- **DFM, industrial finish, and pre-handoff self-audit:** Follow
  [docs/cad-dfm-standard.md](docs/cad-dfm-standard.md) on every printable or
  COTS-mating design: verify against official COTS STEP models; choose print
  orientation first (exploiting symmetry to avoid TPU overhangs and Z-layer
  cantilever snap bending); apply proper fillets, chamfers, and tapered ends
  instead of raw boolean cubes; run automated B-Rep, trajectory, mesh-overhang,
  and `.3mf` unique-ID audits; and visually inspect rendered multi-angle and
  cross-section PNGs via `read_file` before presenting work to the user.
- **Code-based FreeCAD control only:** Control and inspect FreeCAD through its
  Python API, macros, existing-session IPC (`tools/cad/open_in_running.py`), or
  verified RPC bridge. Do not invoke computer-use tools for FreeCAD or ask the
  user to authorize computer use for it. If a code path fails, diagnose and
  repair that path.
- **Session ownership & save-and-close policy:** Follow
  [docs/development.md](docs/development.md): give new working documents a
  unique path under `generated/`, save after meaningful edits and before
  exports, verify ZIP + `Document.xml` integrity, and close finished task-owned
  documents before handoff while preserving unrelated user tabs.
- **Static load optimization:** For load-bearing prints where stiffness or
  material use matters, follow the worked saddle FEA benchmark at
  [designs/enclosure/rail-saddle/studies/r028-wide-saddle/README.md](designs/enclosure/rail-saddle/studies/r028-wide-saddle/README.md)
  using `tools/cad/solid_load_case.py`. Compare deflection and volume against
  the preserved baseline, repeat the preferred design at a finer mesh, and note
  bench tests still required.
- **Visual presentation:** When presenting CAD changes or quantitative analysis
  in chat, embed actual geometry snapshots and computed plots showing the
  relevant interface, with labeled units, loads, shared color scales, and key
  assumptions.

## 5. Domain workflows and scientific rigor

- **Eye-tracker work:** Read [designs/eye-tracker/README.md](designs/eye-tracker/README.md),
  the species README, and [docs/eye-tracker-targeting.md](docs/eye-tracker-targeting.md).
  Verify `active-model.json` checkpoint hashes before changes or exports, and
  keep matched parts together.
- **Pupil Core camera geometry:** Read
  [designs/cameras/pupil-core-eye/README.md](designs/cameras/pupil-core-eye/README.md)
  and instantiate it through `shared.camera.add_camera` so asset hashes and the
  optical datum remain intact.
- **Citations & provenance:** Whenever external sources inform a change, follow
  [CITATIONS.md](CITATIONS.md): register the source in `references.bib`, cite
  its key beside the claim (for example, `[@oshwaSharingPractices]`), record review scope, and verify via
  `python -B tools/check_references.py`.
- **Technical writing:** For new or revised documentation and agent
  instructions, follow `.agents/skills/clear-technical-writing/SKILL.md`.
- **Validation honesty:** Use *checkpoint*, *complete assembly*, and *matched
  parts* consistently. Always distinguish the selected checkpoint from the
  latest candidate, and geometry/ERC/DRC checks from demonstrated physical fit.

## 6. Preservation and historical replay

Never delete supplied assets, immutable accepted checkpoints, matched release
packages, or historical records. Move retired designs or tools to `archive/`
with provenance. Run pre-cleanup historical builders through the isolated
replay workflow in `tools/migration/replay_cleanup.py` (backed by
`archive/migrations/`).
