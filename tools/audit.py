"""Living OSHWA compliance and repository hygiene auditor for SkellyCAD.

Run from the repository root:
    python -B tools/audit.py
    python -B tools/audit.py --strict
    python -B tools/audit.py --json
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import catalog as catalog_mod
import check_references as refs_mod

ROOT = TOOLS_DIR.parent

ALLOWED_STATUS = {'concept', 'prototype', 'release-candidate', 'verified', 'multi-variant'}
ALLOWED_TIERS = {'draft', 'ready', 'certified'}
ALLOWED_VALIDATION = {'passed', 'failed', 'untested', 'partial', 'not-applicable'}
BOM_REQUIRED_HEADERS = [
    'item', 'qty', 'part_name', 'category', 'material_or_spec', 'mpn', 'supplier', 'notes'
]
MOJIBAKE_PATTERNS = ('Â·', 'Ã—', 'â€”', 'â€“', 'â€œ', 'â€\x9d', 'â€™', 'Ã©')
REVISION_PREFIX_RE = re.compile(r'^([a-z][0-9]{3,})(?:-|$)')
KEBAB_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
DISALLOWED_HW_LICENSE_TOKENS = ('-nc', 'noncommercial', '-nd', 'noderivatives', 'proprietary')


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


def extract_md_links(text: str) -> list[str]:
    targets = []
    for match in re.finditer(r'!?\[[^\]]*\]\(([^)]+)\)', text):
        raw = match.group(1).strip()
        if not raw:
            continue
        target = raw.split()[0].split('#')[0].strip('<>')
        if not target or re.match(r'^[a-z][a-z0-9+.-]*:', target, re.I):
            continue
        targets.append(target)
    return targets


def check_root_and_docs_hygiene(root: Path, errors: list[str], warnings: list[str]) -> None:
    # 1. No committed agent drop or scratch folders at root
    for bad in ('.codex-attachments', '.codex-remote-attachments'):
        if (root / bad).exists():
            errors.append(f'Root hygiene: move tool-specific folder `{bad}` into `archive/attachments/`')
    if (root / '.scratch').exists():
        errors.append('Root hygiene: move scratch outputs from `.scratch/` into `generated/`')

    # 2. Multi-layer OSHWA licenses present
    for req in (
        'LICENSE',
        'LICENSES/CERN-OHL-S-2.0.txt',
        'LICENSES/AGPL-3.0-or-later.txt',
        'LICENSES/CC-BY-SA-4.0.txt',
        'docs/oshwa-standard.md',
        'AGENTS.md',
        'README.md',
    ):
        if not (root / req).is_file():
            errors.append(f'Missing required repository file: `{req}`')

    # 3. No binary archive dumps inside docs/
    docs_dir = root / 'docs'
    if docs_dir.is_dir():
        for p in docs_dir.rglob('*'):
            if not p.is_file():
                continue
            name = p.name.lower()
            if name.endswith('.zip') or re.search(r'\.zip\.\d+$', name):
                rel = p.relative_to(root).as_posix()
                errors.append(f'Docs hygiene: binary archive `{rel}` belongs in `archive/migrations/`, not `docs/`')


def check_bom(bom_path: Path, rel_project: str, errors: list[str]) -> bool:
    if not bom_path.is_file():
        return False
    try:
        with bom_path.open('r', encoding='utf-8', newline='') as f:
            reader = csv.reader(f)
            rows = list(reader)
    except Exception as exc:
        errors.append(f'{rel_project}: unreadable BOM.csv ({exc})')
        return False
    if not rows:
        errors.append(f'{rel_project}: BOM.csv is empty')
        return False
    header = [c.strip() for c in rows[0]]
    if header != BOM_REQUIRED_HEADERS:
        errors.append(
            f'{rel_project}: BOM.csv header mismatch; expected {BOM_REQUIRED_HEADERS}, got {header}'
        )
        return False
    data_rows = [r for r in rows[1:] if any(cell.strip() for cell in r)]
    if not data_rows:
        errors.append(f'{rel_project}: BOM.csv has header but no component rows')
        return False
    return True


def check_projects(root: Path, errors: list[str], warnings: list[str]) -> list[dict]:
    designs = root / 'designs'
    root_readme = (root / 'README.md').read_text(encoding='utf-8') if (root / 'README.md').is_file() else ''
    scorecards: list[dict] = []

    if not designs.is_dir():
        errors.append('Missing `designs/` directory')
        return scorecards

    for project_dir in sorted(designs.iterdir(), key=lambda p: p.name):
        if not project_dir.is_dir() or project_dir.name.startswith('.'):
            continue
        rel = project_dir.relative_to(root).as_posix()
        if not KEBAB_RE.match(project_dir.name):
            errors.append(f'Naming: project folder `{rel}` must be lowercase kebab-case')

        readme = project_dir / 'README.md'
        if not readme.is_file():
            errors.append(f'{rel}: missing README.md')

        if f'designs/{project_dir.name}/' not in root_readme:
            errors.append(f'Catalog: active project `{rel}` is not linked in root `README.md`')

        manifest_path = project_dir / 'project.json'
        if not manifest_path.is_file():
            errors.append(f'{rel}: missing required OSHWA manifest `project.json`')
            continue

        try:
            data = json.loads(manifest_path.read_text(encoding='utf-8'))
        except Exception as exc:
            errors.append(f'{rel}: invalid JSON in project.json ({exc})')
            continue

        for field in ('schema_version', 'id', 'name', 'summary', 'status', 'oshwa', 'validation', 'paths'):
            if field not in data:
                errors.append(f'{rel}/project.json: missing required field `{field}`')

        if data.get('id') != project_dir.name:
            errors.append(f"{rel}/project.json: `id` ({data.get('id')!r}) must match folder name `{project_dir.name}`")
        if data.get('status') not in ALLOWED_STATUS:
            errors.append(f"{rel}/project.json: invalid status `{data.get('status')}`")

        oshwa = data.get('oshwa', {})
        tier = oshwa.get('tier', 'draft')
        if tier not in ALLOWED_TIERS:
            errors.append(f'{rel}/project.json: invalid oshwa.tier `{tier}`')
        if tier == 'certified' and not oshwa.get('uid'):
            errors.append(f'{rel}/project.json: oshwa.tier is `certified` but `oshwa.uid` is null/empty')

        licenses = oshwa.get('licenses', {})
        hw_lic = str(licenses.get('hardware', ''))
        if not hw_lic:
            errors.append(f'{rel}/project.json: missing `oshwa.licenses.hardware`')
        elif any(tok in hw_lic.lower() for tok in DISALLOWED_HW_LICENSE_TOKENS):
            errors.append(f'{rel}/project.json: hardware license `{hw_lic}` is not OSHWA-compliant (NC/ND/proprietary)')
        for lic_key in ('software', 'documentation'):
            if not licenses.get(lic_key):
                errors.append(f'{rel}/project.json: missing `oshwa.licenses.{lic_key}`')

        boundary = oshwa.get('non_open_or_mating_components')
        if not isinstance(boundary, list) or not boundary:
            errors.append(f'{rel}/project.json: `oshwa.non_open_or_mating_components` must be a non-empty list')

        val = data.get('validation', {})
        for vkey in ('geometry', 'electrical', 'physical_fit'):
            if val.get(vkey) not in ALLOWED_VALIDATION:
                errors.append(f'{rel}/project.json: invalid validation.{vkey} `{val.get(vkey)}`')

        paths = data.get('paths', {})
        missing_deliverables: list[str] = []
        for pkey in ('source', 'exports', 'bom', 'assembly_guide', 'hero_image'):
            raw_val = paths.get(pkey)
            if not raw_val:
                missing_deliverables.append(pkey)
                continue
            target = (project_dir / raw_val).resolve()
            try:
                rel_target = target.relative_to(root).as_posix()
            except ValueError:
                errors.append(f'{rel}/project.json: paths.{pkey} escapes repository root')
                continue
            if rel_target.startswith('generated/'):
                errors.append(f'{rel}/project.json: paths.{pkey} (`{raw_val}`) must not point into gitignored `generated/`')
            elif not target.exists():
                missing_deliverables.append(f'{pkey} ({raw_val} missing)')
            elif pkey == 'bom':
                if not check_bom(target, rel, errors):
                    missing_deliverables.append('bom (invalid)')

        if missing_deliverables:
            msg = f"{rel}: incomplete OSHWA deliverables: {', '.join(missing_deliverables)}"
            if tier in ('ready', 'certified'):
                errors.append(msg)
            else:
                warnings.append(msg)

        scorecards.append({
            'id': project_dir.name,
            'status': data.get('status'),
            'oshwa_tier': tier,
            'hardware_license': hw_lic,
            'missing': missing_deliverables,
        })

    return scorecards


def check_studies(root: Path, errors: list[str], warnings: list[str]) -> int:
    designs = root / 'designs'
    checked_studies = 0
    if not designs.is_dir():
        return 0

    for studies_dir in sorted(designs.rglob('studies')):
        if not studies_dir.is_dir():
            continue
        if any(p in studies_dir.parts for p in ('checkpoints', 'history', 'references', 'managed_components')):
            continue

        rel_studies = studies_dir.relative_to(root).as_posix()
        seen_prefixes: dict[str, str] = {}

        # Determine owning index README (either studies/README.md or parent/README.md)
        owner_readme = studies_dir / 'README.md'
        if not owner_readme.is_file():
            owner_readme = studies_dir.parent / 'README.md'
        index_text = owner_readme.read_text(encoding='utf-8') if owner_readme.is_file() else ''

        for entry in sorted(studies_dir.iterdir(), key=lambda p: p.name):
            if not entry.is_dir() or entry.name.startswith('.'):
                continue
            checked_studies += 1
            if not KEBAB_RE.match(entry.name):
                errors.append(f'Naming: study folder `{rel_studies}/{entry.name}` must be lowercase kebab-case')
            m = REVISION_PREFIX_RE.match(entry.name)
            if not m:
                errors.append(
                    f'Naming: study folder `{rel_studies}/{entry.name}` must start with zero-padded ID (e.g. `r001-...`)'
                )
            else:
                prefix = m.group(1)
                if prefix in seen_prefixes:
                    errors.append(
                        f'Duplicate revision ID `{prefix}` in `{rel_studies}`: '
                        f'`{seen_prefixes[prefix]}` and `{entry.name}`'
                    )
                else:
                    seen_prefixes[prefix] = entry.name

            if entry.name not in index_text:
                errors.append(
                    f'Unindexed study: `{rel_studies}/{entry.name}` is not linked in '
                    f'`{owner_readme.relative_to(root).as_posix()}`'
                )

    return checked_studies


def check_maintained_markdown(root: Path, errors: list[str]) -> int:
    md_files: list[Path] = []
    for name in ('README.md', 'AGENTS.md', 'CITATIONS.md'):
        p = root / name
        if p.is_file():
            md_files.append(p)
    for rel_dir in ('docs', 'releases', 'archive', 'learning'):
        p = root / rel_dir / 'README.md'
        if p.is_file():
            md_files.append(p)
    docs_dir = root / 'docs'
    if docs_dir.is_dir():
        for p in sorted(docs_dir.glob('*.md')):
            if p not in md_files:
                md_files.append(p)

    designs = root / 'designs'
    if designs.is_dir():
        for p in sorted(designs.rglob('*.md')):
            rel_parts = p.relative_to(designs).parts
            if any(x in rel_parts for x in ('checkpoints', 'references', 'history', 'managed_components', 'studies')):
                # Still check studies/README.md index files
                if not (p.name == 'README.md' and p.parent.name == 'studies'):
                    continue
            md_files.append(p)

    checked_links = 0
    for md in md_files:
        rel_md = md.relative_to(root).as_posix()
        text = md.read_text(encoding='utf-8', errors='replace')
        for bad in MOJIBAKE_PATTERNS:
            if bad in text:
                errors.append(f'Encoding mojibake (`{bad}`) found in `{rel_md}`')
                break
        for target in extract_md_links(text):
            resolved = (md.parent / unquote(target)).resolve()
            checked_links += 1
            try:
                rel_target = resolved.relative_to(root).as_posix()
            except ValueError:
                errors.append(f'Link escapes repository in `{rel_md}` -> `{target}`')
                continue
            if rel_target.startswith('generated/'):
                errors.append(f'Disallowed link to gitignored `generated/` in `{rel_md}` -> `{target}`')
            elif not resolved.exists():
                errors.append(f'Broken link in `{rel_md}` -> `{target}`')
    return checked_links


ALLOWED_RELEASE_STATUS = {'selected', 'review-candidate', 'prototype', 'verified'}


def check_releases_index(root: Path, errors: list[str]) -> int:
    rel_dir = root / 'releases'
    readme = rel_dir / 'README.md'
    if not readme.is_file():
        errors.append('Missing `releases/README.md`')
        return 0
    text = readme.read_text(encoding='utf-8')
    verified_products = 0

    # Release-wide hygiene: no __pycache__, no .pyc, no duplicate -share copies, no empty dirs
    for p in sorted(rel_dir.rglob('*')):
        rel_p = p.relative_to(root).as_posix()
        if p.is_dir():
            if p.name == '__pycache__':
                errors.append(f'Release hygiene: remove bytecode folder `{rel_p}`')
                continue
            if p.name.endswith('-share'):
                errors.append(f'Release hygiene: remove duplicate share folder `{rel_p}`')
            if not any(p.iterdir()):
                errors.append(f'Release hygiene: remove empty directory `{rel_p}`')
        elif p.is_file():
            if p.suffix.lower() == '.pyc':
                errors.append(f'Release hygiene: remove compiled file `{rel_p}`')
            if p.name.endswith('-share.zip'):
                errors.append(f'Release hygiene: use a single canonical `<slug>.zip` instead of `{rel_p}`')

    for category_dir in sorted(rel_dir.iterdir(), key=lambda p: p.name):
        if not category_dir.is_dir() or category_dir.name.startswith('.'):
            continue
        if category_dir.name not in text:
            errors.append(
                f'Unindexed release directory: `releases/{category_dir.name}` is not mentioned in `releases/README.md`'
            )

        for product_dir in sorted(category_dir.iterdir(), key=lambda p: p.name):
            if not product_dir.is_dir() or product_dir.name.startswith('.') or product_dir.name == '__pycache__':
                continue
            rel_prod = product_dir.relative_to(root).as_posix()
            if product_dir.name not in text:
                errors.append(f'Unindexed release product: `{rel_prod}` is not mentioned in `releases/README.md`')

            mpath = product_dir / 'manifest.json'
            if not mpath.is_file():
                errors.append(f'{rel_prod}: missing required release manifest `manifest.json`')
                continue
            try:
                m = json.loads(mpath.read_text(encoding='utf-8'))
            except Exception as exc:
                errors.append(f'{rel_prod}/manifest.json: invalid JSON ({exc})')
                continue

            for req in ('schema_version', 'slug', 'name', 'category', 'release_status', 'source_project', 'entry_markdown', 'stls_dir'):
                if req not in m:
                    errors.append(f'{rel_prod}/manifest.json: missing required field `{req}`')

            if m.get('slug') != product_dir.name:
                errors.append(
                    f"{rel_prod}/manifest.json: `slug` ({m.get('slug')!r}) must match folder name `{product_dir.name}`"
                )
            if m.get('release_status') not in ALLOWED_RELEASE_STATUS:
                errors.append(
                    f"{rel_prod}/manifest.json: invalid release_status `{m.get('release_status')}`"
                )
            src_proj = m.get('source_project')
            if src_proj and not (root / src_proj).is_dir():
                errors.append(f'{rel_prod}/manifest.json: missing source_project `{src_proj}`')

            for fkey in ('entry_markdown', 'interactive_html', 'printable_pdf'):
                fval = m.get(fkey)
                if fval:
                    if not (product_dir / fval).is_file():
                        errors.append(f'{rel_prod}/manifest.json: missing {fkey} `{fval}`')
            stls_dir = m.get('stls_dir')
            if stls_dir and not (product_dir / stls_dir).is_dir():
                errors.append(f'{rel_prod}/manifest.json: missing stls_dir `{stls_dir}`')

            ckpt = m.get('source_checkpoint')
            ckpt_sha = m.get('source_sha256')
            if ckpt:
                ckpt_path = (root / ckpt).resolve()
                if not ckpt_path.is_file():
                    errors.append(f'{rel_prod}/manifest.json: missing source_checkpoint `{ckpt}`')
                elif ckpt_sha:
                    actual = sha256_file(ckpt_path)
                    if actual != ckpt_sha:
                        errors.append(
                            f'{rel_prod}/manifest.json: source_checkpoint SHA-256 mismatch for `{ckpt}`'
                        )

            verified_products += 1

    return verified_products


def check_manifests(root: Path, errors: list[str]) -> int:
    designs = root / 'designs'
    if not designs.is_dir():
        return 0

    # Try loading shared.paths.repository_path if eye-tracker/shared exists
    resolver = None
    et_dir = root / 'designs' / 'eye-tracker'
    if (et_dir / 'shared' / 'paths.py').is_file():
        if str(et_dir) not in sys.path:
            sys.path.insert(0, str(et_dir))
        try:
            from shared.paths import repository_path
            resolver = repository_path
        except Exception:
            resolver = None

    checked = 0
    for name in ('active-model.json', 'review-model.json'):
        for mpath in sorted(designs.rglob(name)):
            if any(x in mpath.parts for x in ('checkpoints', 'history', 'references', 'managed_components')):
                continue
            rel_m = mpath.relative_to(root).as_posix()
            try:
                data = json.loads(mpath.read_text(encoding='utf-8'))
            except Exception as exc:
                errors.append(f'Invalid manifest JSON `{rel_m}`: {exc}')
                continue

            if 'redirect' in data:
                target = (mpath.parent / data['redirect']).resolve()
                if not target.is_file():
                    errors.append(f'Broken manifest redirect in `{rel_m}` -> `{data["redirect"]}`')
                else:
                    checked += 1
                continue

            # Support both eye-tracker (checkpoint/sha256) and camera (native_checkpoint: {path, sha256}) schemas
            records: list[tuple[str, str | None]] = []
            if 'checkpoint' in data and isinstance(data['checkpoint'], str):
                records.append((data['checkpoint'], data.get('sha256')))
            if isinstance(data.get('native_checkpoint'), dict):
                nc = data['native_checkpoint']
                if 'path' in nc:
                    records.append((nc['path'], nc.get('sha256')))
            if isinstance(data.get('parts'), dict):
                for part in data['parts'].values():
                    if isinstance(part, dict) and 'path' in part:
                        records.append((part['path'], part.get('sha256')))

            for raw_path, expected_sha in records:
                resolved = None
                if resolver is not None and root == ROOT:
                    try:
                        resolved = resolver(raw_path)
                    except Exception:
                        resolved = None
                if resolved is None:
                    cand = Path(raw_path)
                    resolved = (root / cand).resolve() if not cand.is_absolute() else cand.resolve()
                if not resolved.is_file():
                    errors.append(f'Missing checkpoint asset in `{rel_m}` -> `{raw_path}`')
                elif expected_sha:
                    actual = sha256_file(resolved)
                    if actual != expected_sha:
                        errors.append(
                            f'Checkpoint SHA-256 mismatch in `{rel_m}` -> `{raw_path}` '
                            f'(expected {expected_sha[:12]}..., got {actual[:12]}...)'
                        )
                    else:
                        checked += 1
                else:
                    checked += 1
    return checked


def check_catalog_freshness(root: Path, errors: list[str]) -> None:
    cat_path = root / 'docs' / 'catalog.md'
    if not cat_path.is_file():
        errors.append('Missing `docs/catalog.md`; run `python -B tools/catalog.py --write`')
        return
    expected = catalog_mod.render_catalog(root)
    actual = cat_path.read_text(encoding='utf-8').replace('\r\n', '\n')
    if actual != expected:
        errors.append('Stale `docs/catalog.md`; run `python -B tools/catalog.py --write`')


def check_citations(root: Path, errors: list[str]) -> int:
    count, bib_errors = refs_mod.check(root)
    for err in bib_errors:
        errors.append(f'Citation: {err}')
    return count


def run_audit(root: Path = ROOT, check_bib: bool = True) -> dict:
    errors: list[str] = []
    warnings: list[str] = []

    check_root_and_docs_hygiene(root, errors, warnings)
    scorecards = check_projects(root, errors, warnings)
    studies_checked = check_studies(root, errors, warnings)
    links_checked = check_maintained_markdown(root, errors)
    releases_checked = check_releases_index(root, errors)
    manifests_checked = check_manifests(root, errors)
    check_catalog_freshness(root, errors)
    bib_count = check_citations(root, errors) if check_bib else 0

    return {
        'passed': len(errors) == 0,
        'errors': errors,
        'warnings': warnings,
        'summary': {
            'projects': len(scorecards),
            'releases': releases_checked,
            'studies_checked': studies_checked,
            'links_checked': links_checked,
            'checkpoint_assets_verified': manifests_checked,
            'references_verified': bib_count,
        },
        'scorecards': scorecards,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--strict', action='store_true', help='Treat warnings as failures')
    parser.add_argument('--json', action='store_true', help='Emit machine-readable JSON report')
    parser.add_argument('--no-bib', action='store_true', help='Skip references.bib citation check')
    args = parser.parse_args(argv)

    result = run_audit(ROOT, check_bib=not args.no_bib)
    if args.strict and result['warnings']:
        result['passed'] = False

    if args.json:
        print(json.dumps(result, indent=2))
        return 0 if result['passed'] else 1

    s = result['summary']
    print('=== SkellyCAD OSHWA & Repository Audit ===')
    print(
        f"Projects: {s['projects']} | Releases: {s['releases']} | Studies: {s['studies_checked']} | "
        f"Links: {s['links_checked']} | Checkpoints: {s['checkpoint_assets_verified']} | "
        f"References: {s['references_verified']}"
    )
    print('')
    print('OSHWA Readiness Scorecard:')
    for card in result['scorecards']:
        missing = ', '.join(card['missing']) if card['missing'] else 'complete'
        print(
            f"  - {card['id']:16s} | status={card['status']:14s} | "
            f"oshwa={card['oshwa_tier']:9s} | hw_lic={card['hardware_license']:14s} | {missing}"
        )

    if result['warnings']:
        print(f"\nWarnings ({len(result['warnings'])}):")
        for w in result['warnings']:
            print(f'  [WARN] {w}')

    if result['errors']:
        print(f"\nErrors ({len(result['errors'])}):")
        for e in result['errors']:
            print(f'  [FAIL] {e}')
        print('\nAUDIT FAILED')
        return 1

    print('\nAUDIT PASSED')
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
