"""Unit tests for the SkellyCAD OSHWA auditor, catalog generator, and scaffolder."""
from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import audit
import catalog
import new_project


def _make_minimal_repo(tmp: Path) -> Path:
    (tmp / 'LICENSES').mkdir(parents=True)
    for name in ('CERN-OHL-S-2.0.txt', 'AGPL-3.0-or-later.txt', 'CC-BY-SA-4.0.txt'):
        (tmp / 'LICENSES' / name).write_text('license\n', encoding='utf-8')
    (tmp / 'LICENSE').write_text('Multi-layer license\n', encoding='utf-8')
    (tmp / 'AGENTS.md').write_text('# Agents\n', encoding='utf-8')
    (tmp / 'CITATIONS.md').write_text('# Citations\n', encoding='utf-8')
    (tmp / 'docs').mkdir()
    (tmp / 'docs' / 'oshwa-standard.md').write_text('# OSHWA Standard\n', encoding='utf-8')
    (tmp / 'releases').mkdir()
    (tmp / 'releases' / 'README.md').write_text('# Releases\n', encoding='utf-8')
    (tmp / 'archive').mkdir()
    (tmp / 'archive' / 'README.md').write_text('# Archive\n', encoding='utf-8')
    (tmp / 'learning').mkdir()
    (tmp / 'learning' / 'README.md').write_text('# Learning\n', encoding='utf-8')
    (tmp / 'designs').mkdir()

    proj = new_project.scaffold_project('demo-part', 'Demo Part', 'Test hardware.', root=tmp)
    (proj / 'docs' / 'images' / 'hero.png').write_bytes(b'\x89PNG\r\n\x1a\n')
    data = json.loads((proj / 'project.json').read_text(encoding='utf-8'))
    data['oshwa']['tier'] = 'ready'
    (proj / 'project.json').write_text(json.dumps(data, indent=2), encoding='utf-8')

    (tmp / 'README.md').write_text(
        '# Repo\n\n- [Demo Part](designs/demo-part/README.md)\n', encoding='utf-8'
    )
    (tmp / 'docs' / 'catalog.md').write_text(catalog.render_catalog(tmp), encoding='utf-8')
    return tmp


class TestAuditAndScaffolding(unittest.TestCase):
    def test_clean_minimal_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = _make_minimal_repo(Path(td))
            res = audit.run_audit(root, check_bib=False)
            self.assertTrue(res['passed'], res['errors'])
            self.assertEqual(res['errors'], [])

    def test_rejects_duplicate_study_revision_ids(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = _make_minimal_repo(Path(td))
            studies = root / 'designs' / 'demo-part' / 'studies'
            (studies / 'r001-first').mkdir(parents=True)
            (studies / 'r001-second').mkdir(parents=True)
            (studies / 'README.md').write_text(
                '# Studies\n- [r001-first](r001-first/)\n- [r001-second](r001-second/)\n',
                encoding='utf-8',
            )
            res = audit.run_audit(root, check_bib=False)
            self.assertFalse(res['passed'])
            self.assertTrue(any('Duplicate revision ID `r001`' in e for e in res['errors']))

    def test_rejects_unindexed_study(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = _make_minimal_repo(Path(td))
            (root / 'designs' / 'demo-part' / 'studies' / 'r001-orphan').mkdir(parents=True)
            res = audit.run_audit(root, check_bib=False)
            self.assertFalse(res['passed'])
            self.assertTrue(any('Unindexed study' in e for e in res['errors']))

    def test_rejects_generated_link_and_mojibake(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = _make_minimal_repo(Path(td))
            (root / 'generated' / 'demo-part').mkdir(parents=True)
            (root / 'generated' / 'demo-part' / 'preview.png').write_bytes(b'x')
            readme = root / 'designs' / 'demo-part' / 'README.md'
            readme.write_text(
                readme.read_text(encoding='utf-8')
                + '\nBad link: [preview](../../generated/demo-part/preview.png) Â· oops\n',
                encoding='utf-8',
            )
            res = audit.run_audit(root, check_bib=False)
            self.assertFalse(res['passed'])
            self.assertTrue(any('generated/' in e for e in res['errors']))
            self.assertTrue(any('mojibake' in e.lower() for e in res['errors']))

    def test_rejects_noncommercial_hardware_license(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = _make_minimal_repo(Path(td))
            mpath = root / 'designs' / 'demo-part' / 'project.json'
            data = json.loads(mpath.read_text(encoding='utf-8'))
            data['oshwa']['licenses']['hardware'] = 'CC-BY-NC-SA-4.0'
            mpath.write_text(json.dumps(data, indent=2), encoding='utf-8')
            res = audit.run_audit(root, check_bib=False)
            self.assertFalse(res['passed'])
            self.assertTrue(any('not OSHWA-compliant' in e for e in res['errors']))

    def test_rejects_codex_root_folder_and_zip_in_docs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = _make_minimal_repo(Path(td))
            (root / '.codex-attachments').mkdir()
            (root / 'docs' / 'dump.zip.001').write_bytes(b'123')
            res = audit.run_audit(root, check_bib=False)
            self.assertFalse(res['passed'])
            self.assertTrue(any('.codex-attachments' in e for e in res['errors']))
            self.assertTrue(any('dump.zip.001' in e for e in res['errors']))

    def test_scaffold_study_allocates_next_id(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = _make_minimal_repo(Path(td))
            owner = root / 'designs' / 'demo-part'
            s1 = new_project.scaffold_study(owner, 'first-trial')
            s2 = new_project.scaffold_study(owner, 'second-trial', parent='r001')
            self.assertEqual(s1.name, 'r001-first-trial')
            self.assertEqual(s2.name, 'r002-second-trial')


if __name__ == '__main__':
    unittest.main()
