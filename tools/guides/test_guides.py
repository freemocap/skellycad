"""Unit tests for the shared SkellyCAD Product Guide compiler (`tools/guides/`)."""
from __future__ import annotations

import base64
import json
from pathlib import Path
import struct
import sys
import tempfile
import unittest
import zipfile
import zlib

TOOLS_DIR = Path(__file__).resolve().parents[1]
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from guides import THREE_BUNDLE_PATH
from guides.markdown_parser import (
    extract_bom_note,
    inline_md,
    parse_figures,
    parse_sections_and_meta,
    parse_table,
)
from guides.mesh_packer import (
    embed_image,
    load_three_bundle,
    pack_submesh,
    read_binary_stl,
    rotate_tris,
    split_loose_components,
)
from guides.packaging import build_zip


def _write_unit_cube_stl(path: Path) -> None:
    """Write a minimal closed 1x1x1 mm binary STL cube (12 triangles)."""
    verts = [
        (0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (1.0, 1.0, 0.0), (0.0, 1.0, 0.0),
        (0.0, 0.0, 1.0), (1.0, 0.0, 1.0), (1.0, 1.0, 1.0), (0.0, 1.0, 1.0),
    ]
    faces = [
        (0, 2, 1), (0, 3, 2),  # bottom
        (4, 5, 6), (4, 6, 7),  # top
        (0, 1, 5), (0, 5, 4),  # front
        (2, 3, 7), (2, 7, 6),  # back
        (0, 4, 7), (0, 7, 3),  # left
        (1, 2, 6), (1, 6, 5),  # right
    ]
    with open(path, "wb") as fh:
        fh.write(b"unit-cube".ljust(80, b"\x00"))
        fh.write(struct.pack("<I", len(faces)))
        for a, b, c in faces:
            va, vb, vc = verts[a], verts[b], verts[c]
            fh.write(struct.pack("<12fH", 0.0, 0.0, 0.0, *va, *vb, *vc, 0))


class TestGuidesEngine(unittest.TestCase):
    def test_markdown_parsing_and_figures(self) -> None:
        md = """# Demo Guide

> **Eyebrow:** FreeMoCap Docs
> **Doc Type:** Product Guide

Lead line one.
Lead line two with **bold** and `code`.

## Technical Figures

### Fig. 1 — Assembled View
- **Image:** `images/fig1.png`
- **Caption:** Sample caption.

## Included STL Files

| # | Part | File |
| --- | --- | --- |
| 1 | Cube | `stls/cube.stl` |

*Note:* Printed in PETG.
"""
        title, meta, lead, sections = parse_sections_and_meta(md)
        self.assertEqual(title, "Demo Guide")
        self.assertEqual(meta["Eyebrow"], "FreeMoCap Docs")
        self.assertIn("<strong>bold</strong>", inline_md(lead))
        self.assertIn('<span class="mono">code</span>', inline_md(lead))

        figs = parse_figures(sections["Technical Figures"])
        self.assertEqual(figs["Fig.1"]["Image"], "images/fig1.png")
        self.assertEqual(figs["Fig.1"]["Caption"], "Sample caption.")

        rows = parse_table(sections["Included STL Files"])
        self.assertEqual(rows, [["1", "Cube", "`stls/cube.stl`"]])
        self.assertEqual(extract_bom_note(sections["Included STL Files"]), "Printed in PETG.")

    def test_stl_reader_packer_and_splitter(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "cube.stl"
            _write_unit_cube_stl(p)
            tris, metrics = read_binary_stl(p)
            self.assertEqual(metrics["triangles"], 12)
            self.assertEqual((metrics["dx"], metrics["dy"], metrics["dz"]), (1.0, 1.0, 1.0))
            self.assertEqual(metrics["volume_mm3"], 1.0)

            islands = split_loose_components(tris)
            self.assertEqual(len(islands), 1)

            rotated = rotate_tris(tris, "rx90")
            self.assertEqual(len(rotated), 12)

            packed = pack_submesh(tris, [0.2, 0.4, 0.6], smooth=True)
            self.assertEqual(packed["n"], 12)
            raw = zlib.decompress(base64.b64decode(packed["b64"]))
            self.assertEqual(len(raw), 12 * 18)

    def test_embed_image_and_canonical_zip(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "demo-guide"
            (root / "images").mkdir(parents=True)
            (root / "stls").mkdir()
            (root / "viewer").mkdir()
            (root / "__pycache__").mkdir()
            (root / "images" / "fig.png").write_bytes(b"\x89PNG\r\n\x1a\n")
            (root / "stls" / "part.stl").write_bytes(b"stl")
            (root / "demo-guide.html").write_text("<html></html>", encoding="utf-8")
            (root / "build-demo-guide.py").write_text("# builder", encoding="utf-8")
            (root / "viewer" / "scene.json").write_text("{}", encoding="utf-8")
            (root / "__pycache__" / "x.pyc").write_bytes(b"pyc")

            uri = embed_image(root, "images/fig.png")
            self.assertTrue(uri.startswith("data:image/png;base64,"))

            zpath = Path(td) / "demo-guide.zip"
            build_zip(root, zpath, "demo-guide")
            with zipfile.ZipFile(zpath) as zf:
                names = set(zf.namelist())
            self.assertIn("demo-guide/demo-guide.html", names)
            self.assertIn("demo-guide/stls/part.stl", names)
            self.assertNotIn("demo-guide/build-demo-guide.py", names)
            self.assertFalse(any("viewer/" in n or "__pycache__/" in n for n in names))

    def test_three_bundle_present(self) -> None:
        self.assertTrue(THREE_BUNDLE_PATH.is_file())
        bundle = load_three_bundle()
        self.assertGreater(len(bundle), 100_000)


if __name__ == "__main__":
    unittest.main()
