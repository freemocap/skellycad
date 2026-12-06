# SkellyCAD OSHWA Standard and Repository Organization

This document is the single authoritative specification for organizing,
licensing, documenting, and auditing hardware in SkellyCAD. It follows
[OSHWA Best Practices for Open Source Hardware 1.0](../references.bib)
[@oshwaSharingPractices; @oshwaDefinition10] and defines the exact rules
checked by `python -B tools/audit.py`.

## 1. Repository layout

Every top-level folder has one clear responsibility. Do not mix active hardware
products, courses, migration archives, or scratch outputs.

| Top-level path | Ownership and contents | Tracked in Git? |
| --- | --- | --- |
| `designs/` | **Active open-source hardware projects only.** Each project or variant conforms to the OSHWA project contract below. | Yes (Git + LFS) |
| `releases/` | Curated portable release packets (print packs, guides, tagged bundles) linked to exact source revisions. | Yes (Git + LFS) |
| `learning/` | Educational courses and exercises (`cad-foundations/`, `kicad-foundations/`). | Yes (Git + LFS) |
| `archive/` | Preserved historical designs (`mouse-hats/`, `og0tc/`, `pupil-core-eye-inherited/`), migration records and archives (`archive/migrations/`), superseded proposals (`archive/docs/`), one-off scripts (`archive/tools/`), and supplied attachments (`archive/attachments/`). | Yes (Git + LFS) |
| `docs/` | Lean, living engineering guides and the generated cross-project catalog (`docs/catalog.md`). No binary archives or stale proposals. | Yes (Git) |
| `tools/` | Maintained repository auditing, catalog, scaffolding, citation, CAD, electronics, and replay tooling. | Yes (Git) |
| `LICENSES/` | Full SPDX license texts (`CERN-OHL-S-2.0`, `AGPL-3.0-or-later`, `CC-BY-SA-4.0`). | Yes (Git) |
| `generated/` | Disposable local working runs, verification reports, and FreeCAD session recovery files. **Never link here from committed documentation.** | No (`.gitignore`) |
| `.cad-tools/` | Local pinned FreeCAD and runtime installations. | No (`.gitignore`) |
| `old-cad-playground/` | Untouched pre-migration import source kept until the user removes it. | No (`.gitignore`) |

## 2. Multi-layer OSHWA licensing

Open-source hardware spans physical designs, software/firmware, and written
documentation [@oshwaDefinition10; @cernOhlS20; @ccBySa40]. SkellyCAD uses
three complementary reciprocal licenses (declared in root [LICENSE](../LICENSE)):

- **Hardware designs** (CAD, PCB layouts, mechanical exports): `CERN-OHL-S-2.0` (`LICENSES/CERN-OHL-S-2.0.txt`)
- **Software, parametric scripts, tools, and firmware**: `AGPL-3.0-or-later` (`LICENSES/AGPL-3.0-or-later.txt`)
- **Documentation, BOMs, guides, and figures**: `CC-BY-SA-4.0` (`LICENSES/CC-BY-SA-4.0.txt`)

### Non-open and third-party boundary

- OSHWA open hardware licenses must not carry non-commercial (`NC`) or
  no-derivative (`ND`) restrictions on the hardware design itself
  [@oshwaDefinition10].
- Third-party anatomical datasets or vendor assets with different licenses
  (for example, Ratlas-LH under `CC BY-NC-SA 4.0`) belong strictly inside
  `references/` with their original license preserved. They must never be
  redistributed as part of an OSHWA hardware export or release package.
- Every project must explicitly list commercial off-the-shelf (COTS) hardware,
  mating components, and reference-only inputs in `project.json` under
  `oshwa.non_open_or_mating_components`.

## 3. Standard OSHWA project layout

Every active hardware project under `designs/<project>/` (and, where a project
has distinct part families or hardware variants, each owned family or variant)
follows this layout:

```text
designs/<project>/
├── project.json         # Required: machine-readable OSHWA + status manifest
├── README.md            # Required: concise front door (overview, hero image, status, links, license)
├── BOM.csv              # Required for prototype+: standardized Bill of Materials
├── src/                 # Editable native design sources (FreeCAD, Python, KiCad, firmware)
├── exports/             # Committed manufacturing/exchange files (STEP, STL, 3MF, Gerbers)
├── docs/
│   ├── assembly.md      # Print/fabrication settings, build steps, and validation scope
│   └── images/          # Committed hero render and assembly figures
├── checkpoints/         # Immutable frozen native assemblies + SHA-256 manifests
├── studies/             # Active experiments: rNNN-<kebab-slug>/ (unique per owner)
├── references/          # Third-party/mating inputs with explicit provenance and licenses
└── history/             # history/README.md chronology + archived prior source snapshots
```

### Multi-family and multi-variant projects

- **Part families** (for example, `designs/enclosure/`): Group distinct
  hardware components into durable family directories (`frame/`,
  `rail-saddle/`, `corner-joints/`, `hangers-clips/`, `optics/`). Each family
  has its own revision sequence so revision IDs never collide across unrelated
  parts.
- **Species and variants** (for example, `designs/eye-tracker/`): Keep shared
  anatomy with the species (`mouse/anatomy/`, `rat/anatomy/`) and place
  hardware variants under `variants/<variant>/`.
- Omit empty subdirectories until they hold real files, except `project.json`
  and `README.md`, which every active project requires.

## 4. Machine-readable manifest (`project.json`)

Every top-level project under `designs/` requires a `project.json` file. The
auditor (`tools/audit.py`) and catalog generator (`tools/catalog.py`) read this
file directly.

```json
{
  "schema_version": "1.0",
  "id": "charuco-frame",
  "name": "ChArUco Board Edge Frame",
  "summary": "Printable flush edge trim and corner clips for 4 mm Coroplast ChArUco boards.",
  "status": "prototype",
  "oshwa": {
    "tier": "draft",
    "uid": null,
    "licenses": {
      "hardware": "CERN-OHL-S-2.0",
      "software": "AGPL-3.0-or-later",
      "documentation": "CC-BY-SA-4.0"
    },
    "non_open_or_mating_components": [
      "4 mm corrugated polypropylene (Coroplast) calibration board (COTS mating substrate)"
    ]
  },
  "selected_revision": null,
  "review_candidate": "r004",
  "validation": {
    "geometry": "passed",
    "electrical": "not-applicable",
    "physical_fit": "untested"
  },
  "paths": {
    "source": "src/",
    "exports": "exports/",
    "bom": "BOM.csv",
    "assembly_guide": "docs/assembly.md",
    "hero_image": "docs/images/hero.png"
  }
}
```

### Allowed status and tier values

- `status`: `concept`, `prototype`, `release-candidate`, `verified`, or `multi-variant`
- `oshwa.tier`:
  - `draft`: Active development; missing some OSHWA release deliverables (reported as warnings by `tools/audit.py`).
  - `ready`: Meets all OSHWA Best Practices 1.0 requirements (editable source, committed exports, `BOM.csv`, `docs/assembly.md`, hero image, valid open licenses, explicit open boundary). All checks are hard errors in `tools/audit.py`.
  - `certified`: Registered with OSHWA and carrying a non-null `oshwa.uid` (for example, `US000123`).
- `validation.*`: `passed`, `failed`, `untested`, `partial`, or `not-applicable`.
  Keep geometry checks, electrical checks, fabrication, and physical fit
  explicitly separate.

## 5. Standardized Bill of Materials (`BOM.csv`)

Use UTF-8 CSV with these header columns:

```text
item,qty,part_name,category,material_or_spec,mpn,supplier,notes
```

- `category`: `printed`, `fastener`, `cots`, `pcb`, `electronic`, `stock`, or `reference`
- Always include printed parts, fasteners, stock materials, and COTS components
  needed to assemble the device so a builder never has to guess.

## 6. Naming, revisions, and selections

1. **Lowercase kebab-case** for all new directories and filenames.
2. **Revision-first, three-digit zero-padded** directory names for studies and
   checkpoints: `r001-initial-frame`, `w006-eye-world`, `e001-connected-draft`.
3. **Unique ID per owner**: Never allocate two directories with the same
   revision prefix (`r052-*`) inside the same owner directory.
4. **Keep `src/` clean**: Maintain the current editable build scripts in `src/`
   and use Git history for routine edits. Move superseded script copies
   (`build_r001.py`, `build_r002.py`) into `history/` rather than letting them
   accumulate beside current `src/build.py`.
5. **Keep READMEs concise**: A project `README.md` is a front door (overview,
   hero image, current status, open/edit/export/BOM/assembly links, license,
   boundary). Move superseded revision narratives to `history/README.md`.
6. **Never link to `generated/` from committed docs**: If a preview image,
   native `.FCStd`, or print export is referenced by a committed `README.md`,
   commit it in `docs/images/`, `exports/`, `checkpoints/`, or `releases/`.
7. **Selections remain explicit**: Keep one authoritative `active-model.json`
   for selected assemblies and `review-model.json` for candidates. Never
   promote a candidate solely because it has a higher revision number.

## 7. Auditing and scaffolding commands

Run these commands from the repository root using the CAD tools Python
environment (or any Python 3.11+ interpreter):

```powershell
# Audit the entire repository against this standard
python -B tools/audit.py

# Regenerate the cross-project catalog (docs/catalog.md)
python -B tools/catalog.py --write

# Scaffold a new OSHWA-compliant project under designs/
python -B tools/new_project.py project my-new-fixture --name "My New Fixture"

# Scaffold a new revision study inside an existing owner
python -B tools/new_project.py study designs/enclosure/rail-saddle --slug wide-arm-v2

# Validate citations and tests
python -B tools/check_references.py
python -B -m unittest discover -s tools -p "test_*.py" -v
```

## 8. Replaying historical builders

Pre-cleanup builders and archived collections (`archive/designs/mouse-hats/`,
`archive/migrations/repo-cleanup-2026-10-31/`) remain replayable through the
isolated replay harness:

```powershell
python -B tools/migration/replay_cleanup.py prepare --name review
python -B tools/migration/replay_cleanup.py run --name review --runtime freecad --script designs/eye-tracker/mouse/build.py
```

Historical archives under `archive/migrations/` use Git LFS. Do not repack or
modify frozen archive volumes during routine work.
