"""Scaffold OSHWA-compliant projects and uniquely numbered studies in SkellyCAD.

Examples:
    python -B tools/new_project.py project camera-tripod --name "Camera Tripod Adapter"
    python -B tools/new_project.py study designs/enclosure/rail-saddle --slug reinforced-jaw
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
KEBAB_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
REV_RE = re.compile(r'^([a-z])([0-9]{3,})(?:-|$)')


def scaffold_project(slug: str, name: str, summary: str, root: Path = ROOT) -> Path:
    if not KEBAB_RE.match(slug):
        raise ValueError(f'Project slug must be lowercase kebab-case: {slug!r}')
    dest = root / 'designs' / slug
    if dest.exists():
        raise FileExistsError(f'Project directory already exists: {dest}')

    for sub in ('src', 'exports', 'docs/images', 'studies', 'references', 'history'):
        (dest / sub).mkdir(parents=True, exist_ok=True)

    manifest = {
        'schema_version': '1.0',
        'id': slug,
        'name': name,
        'summary': summary,
        'status': 'concept',
        'oshwa': {
            'tier': 'draft',
            'uid': None,
            'licenses': {
                'hardware': 'CERN-OHL-S-2.0',
                'software': 'AGPL-3.0-or-later',
                'documentation': 'CC-BY-SA-4.0',
            },
            'non_open_or_mating_components': [
                'TBD — list any COTS fasteners, electronics, or mating parts before marking tier=ready'
            ],
        },
        'selected_revision': None,
        'review_candidate': None,
        'validation': {
            'geometry': 'untested',
            'electrical': 'not-applicable',
            'physical_fit': 'untested',
        },
        'paths': {
            'source': 'src/',
            'exports': 'exports/',
            'bom': 'BOM.csv',
            'assembly_guide': 'docs/assembly.md',
            'hero_image': 'docs/images/hero.png',
        },
    }
    (dest / 'project.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    (dest / 'BOM.csv').write_text(
        'item,qty,part_name,category,material_or_spec,mpn,supplier,notes\n'
        '1,1,Primary printed part,printed,PETG (0.2 mm layers),N/A,Self-printed,Replace with real parts\n',
        encoding='utf-8',
    )
    (dest / 'docs' / 'assembly.md').write_text(
        f'# {name} — Build and Assembly Guide\n\n'
        '## Print / fabrication settings\n\n- Units: millimeters at 100% scale.\n\n'
        '## Assembly steps\n\n1. Document build steps here.\n\n'
        '## Validation status\n\n- Geometry: untested\n- Physical fit: untested\n',
        encoding='utf-8',
    )
    (dest / 'README.md').write_text(
        f'# {name}\n\n{summary}\n\n'
        '## Status\n\n'
        '- **Selected complete assembly:** None\n'
        '- **Current review candidate:** None\n'
        '- **Validation:** Geometry untested; physical fit untested\n\n'
        '## Quick links\n\n'
        '- **Editable source:** [src/](src/)\n'
        '- **Exports:** [exports/](exports/)\n'
        '- **Bill of Materials:** [BOM.csv](BOM.csv)\n'
        '- **Build & assembly guide:** [docs/assembly.md](docs/assembly.md)\n\n'
        '## Licensing\n\n'
        'Hardware designs under `CERN-OHL-S-2.0`, scripts under `AGPL-3.0-or-later`, '
        'and documentation under `CC-BY-SA-4.0` (see root [LICENSE](../../LICENSE)).\n',
        encoding='utf-8',
    )
    return dest


def next_revision_id(studies_dir: Path, series: str = 'r') -> str:
    highest = 0
    if studies_dir.is_dir():
        for child in studies_dir.iterdir():
            if not child.is_dir():
                continue
            m = REV_RE.match(child.name)
            if m and m.group(1) == series:
                highest = max(highest, int(m.group(2)))
    return f'{series}{highest + 1:03d}'


def scaffold_study(owner: Path, slug: str, series: str = 'r', parent: str | None = None) -> Path:
    if not KEBAB_RE.match(slug):
        raise ValueError(f'Study slug must be lowercase kebab-case: {slug!r}')
    if not re.fullmatch(r'[a-z]', series):
        raise ValueError(f'Series prefix must be a single lowercase letter: {series!r}')
    studies_dir = owner / 'studies'
    studies_dir.mkdir(parents=True, exist_ok=True)
    rev_id = next_revision_id(studies_dir, series)
    dest = studies_dir / f'{rev_id}-{slug}'
    if dest.exists():
        raise FileExistsError(f'Study already exists: {dest}')
    dest.mkdir(parents=True, exist_ok=False)
    parent_line = f'- **Parent:** `{parent}`\n' if parent else '- **Parent:** None recorded\n'
    (dest / 'README.md').write_text(
        f'# {rev_id.upper()} {slug.replace("-", " ")}\n\n'
        f'{parent_line}'
        '- **Status:** Active study (untested)\n\n'
        '## Goal\n\nDescribe the geometric or engineering hypothesis tested in this study.\n',
        encoding='utf-8',
    )
    return dest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_proj = sub.add_parser('project', help='Scaffold a new OSHWA hardware project under designs/')
    p_proj.add_argument('slug', help='Lowercase kebab-case folder name')
    p_proj.add_argument('--name', required=True, help='Human-readable project title')
    p_proj.add_argument('--summary', default='Open-source hardware design.', help='One-line summary')

    p_study = sub.add_parser('study', help='Allocate the next unique study ID inside an owner')
    p_study.add_argument('owner', help='Path to project or part-family directory (e.g. designs/enclosure/rail-saddle)')
    p_study.add_argument('--slug', required=True, help='Lowercase kebab-case study description')
    p_study.add_argument('--series', default='r', help='Single-letter series prefix (default: r)')
    p_study.add_argument('--parent', default=None, help='Parent revision identifier')

    args = parser.parse_args(argv)
    if args.cmd == 'project':
        dest = scaffold_project(args.slug, args.name, args.summary, ROOT)
        print(f'Created project: {dest.relative_to(ROOT).as_posix()}')
        print('Next steps: add a hero image, link the project in root README.md, then run:')
        print('  python -B tools/catalog.py --write')
        print('  python -B tools/audit.py')
        return 0

    owner_path = (ROOT / args.owner).resolve()
    if not owner_path.is_relative_to(ROOT / 'designs'):
        print('Owner path must live under designs/', file=sys.stderr)
        return 1
    dest = scaffold_study(owner_path, args.slug, args.series, args.parent)
    print(f'Created study: {dest.relative_to(ROOT).as_posix()}')
    print('Next step: link this study in the owning README.md, then run: python -B tools/audit.py')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
