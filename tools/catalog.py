"""Generate and verify docs/catalog.md from active designs/*/project.json manifests."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = ROOT / 'docs' / 'catalog.md'


def load_projects(root: Path = ROOT) -> list[tuple[Path, dict]]:
    designs = root / 'designs'
    items: list[tuple[Path, dict]] = []
    if not designs.is_dir():
        return items
    for child in sorted(designs.iterdir(), key=lambda p: p.name):
        if not child.is_dir() or child.name.startswith('.'):
            continue
        manifest = child / 'project.json'
        if manifest.is_file():
            items.append((child, json.loads(manifest.read_text(encoding='utf-8'))))
    return items


def count_studies(project_dir: Path) -> int:
    total = 0
    for studies_dir in project_dir.rglob('studies'):
        if not studies_dir.is_dir():
            continue
        if any(p in studies_dir.parts for p in ('checkpoints', 'history', 'references', 'managed_components')):
            continue
        total += sum(1 for d in studies_dir.iterdir() if d.is_dir() and not d.name.startswith('.'))
    return total


def render_catalog(root: Path = ROOT) -> str:
    projects = load_projects(root)
    lines = [
        '# SkellyCAD Hardware Catalog',
        '',
        'Generated automatically from `designs/*/project.json` by `python -B tools/catalog.py --write`.',
        'Do not edit by hand; update the owning `project.json` and regenerate.',
        '',
        '## Active Open-Source Hardware Projects',
        '',
        '| Project | Status | OSHWA Tier | Hardware License | Selected | Review Candidate | Studies | Entry |',
        '| --- | --- | --- | --- | --- | --- | ---: | --- |',
    ]
    for project_dir, data in projects:
        rel = project_dir.relative_to(root).as_posix()
        oshwa = data.get('oshwa', {})
        tier = oshwa.get('tier', 'draft')
        uid = oshwa.get('uid')
        tier_label = f'{tier} (`{uid}`)' if uid else tier
        hw_lic = oshwa.get('licenses', {}).get('hardware', 'unspecified')
        selected = data.get('selected_revision') or 'none'
        candidate = data.get('review_candidate') or 'none'
        studies = count_studies(project_dir)
        lines.append(
            f"| **{data.get('name', project_dir.name)}** | `{data.get('status', 'unknown')}` | "
            f"{tier_label} | `{hw_lic}` | `{selected}` | `{candidate}` | {studies} | "
            f"[README](../{rel}/README.md) |"
        )

    lines.extend([
        '',
        '## Validation & OSHWA Deliverable Matrix',
        '',
        '| Project | Geometry | Electrical | Physical Fit | BOM | Assembly Guide | Exports |',
        '| --- | --- | --- | --- | --- | --- | --- |',
    ])
    for project_dir, data in projects:
        rel = project_dir.relative_to(root).as_posix()
        val = data.get('validation', {})
        paths = data.get('paths', {})

        def link_or_dash(key: str, label: str) -> str:
            target = paths.get(key)
            if not target:
                return '—'
            resolved = (project_dir / target).resolve()
            if not resolved.exists():
                return 'missing'
            rel_from_docs = Path('..', resolved.relative_to(root)).as_posix()
            return f'[{label}]({rel_from_docs})'

        lines.append(
            f"| `{data.get('id', project_dir.name)}` | `{val.get('geometry', 'untested')}` | "
            f"`{val.get('electrical', 'not-applicable')}` | `{val.get('physical_fit', 'untested')}` | "
            f"{link_or_dash('bom', 'BOM.csv')} | {link_or_dash('assembly_guide', 'Guide')} | "
            f"{link_or_dash('exports', 'Exports')} |"
        )

    lines.extend([
        '',
        '## Non-Hardware Collections',
        '',
        '- **Portable release packets:** [releases/README.md](../releases/README.md)',
        '- **Learning courses (CAD & KiCad Foundations):** [learning/README.md](../learning/README.md)',
        '- **Preserved historical archive & migration records:** [archive/README.md](../archive/README.md)',
        '',
    ])
    return '\n'.join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Write docs/catalog.md')
    parser.add_argument('--check', action='store_true', help='Exit non-zero if docs/catalog.md is stale')
    args = parser.parse_args(argv)

    rendered = render_catalog(ROOT)
    if args.write:
        CATALOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        CATALOG_PATH.write_text(rendered, encoding='utf-8')
        print(f'Wrote {CATALOG_PATH.relative_to(ROOT).as_posix()}')
        return 0
    if args.check:
        if not CATALOG_PATH.is_file():
            print('Missing docs/catalog.md; run: python -B tools/catalog.py --write', file=sys.stderr)
            return 1
        current = CATALOG_PATH.read_text(encoding='utf-8').replace('\r\n', '\n')
        if current != rendered:
            print('Stale docs/catalog.md; run: python -B tools/catalog.py --write', file=sys.stderr)
            return 1
        print('docs/catalog.md is up to date')
        return 0

    print(rendered)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
