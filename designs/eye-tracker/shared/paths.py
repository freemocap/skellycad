"""Resolve retained pre-cleanup asset identifiers without filesystem aliases."""
from pathlib import Path
from functools import lru_cache
import json

ROOT = Path(__file__).resolve().parents[3]


LEGACY_ARCHIVE_ALIASES = {
    'designs/cameras/pupil-core-eye-inherited': 'archive/designs/pupil-core-eye-inherited',
    'designs/cameras/og0tc': 'archive/designs/og0tc',
    'designs/mouse-hats': 'archive/designs/mouse-hats',
    'designs/cad-foundations': 'learning/cad-foundations',
    'designs/kicad-foundations': 'learning/kicad-foundations',
    'docs/migration': 'archive/migrations',
}


@lru_cache(maxsize=1)
def aliases():
    return json.loads((ROOT / 'archive/migrations/repo-cleanup-2026-10-31/path-aliases.json').read_text())


def _apply_alias_map(name, mapping):
    for old, new in mapping.items():
        if name == old or name.startswith(old + '/'):
            return new + name[len(old):]
    return name


def repository_path(value):
    path = Path(str(value).replace('\\', '/'))
    if path.is_absolute():
        path = path.resolve().relative_to(ROOT)
    name = path.as_posix()
    name = _apply_alias_map(name, aliases())
    name = _apply_alias_map(name, LEGACY_ARCHIVE_ALIASES)
    resolved = (ROOT / name).resolve()
    if not resolved.is_relative_to(ROOT):
        raise ValueError('Asset must stay within the repository')
    return resolved
