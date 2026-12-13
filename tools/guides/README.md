# SkellyCAD Shared Product Guide Engine (`tools/guides/`)

Shared compiler utilities and bundled runtime assets for building **100%
standalone, offline interactive HTML + printable Letter PDF + canonical portable
ZIP** product guides from Markdown sources under `releases/`.

## Core Design Contract

1. **Standalone deliverables per core product:** Every external guide compiles
   to a single self-contained `.html` file (with Three.js, compressed 3D scene
   meshes, STL inspector meshes, and base64-inlined images embedded directly),
   a balanced printable `.pdf`, and a single canonical `<slug>.zip` ready to
   email or share without needing the repository.
2. **One shared engine, zero copy-pasted infrastructure:**
   - `markdown_parser.py` — stdlib Markdown/table/figure parser.
   - `mesh_packer.py` — binary STL reader, loose-shell splitter, quantized
     `int16` + `zlib` + `base64` scene mesh packer, and base64 image inliner.
   - `packaging.py` — headless Edge/Chrome PDF renderer, canonical single-ZIP
     packager, and `releases/*/*/manifest.json` discovery.
   - `assets/three.bundle.min.js` — single canonical copy of Three.js r170 +
     `OrbitControls` + `RoomEnvironment` shared across all guides.
3. **Active Standalone Guides:**
   - **Body Tracking** (`freemocap-camera-cube-enclosure`): standalone Three.js
     PBR workbench for the 5-camera 17-rail 2020 cube.
   - **Eye Tracking** (`freemocap-monocular-rodent-eye-tracker` + per-variant
     Rat `R43` and `W06` print packs): standalone interactive HTML, 3-page PDF,
     and portable ZIP for the Mouse Monocular `R19` eye tracker.

## Usage

```powershell
# List all releases and guide statuses
python -B tools/guides/build.py --list

# Verify manifests, deliverables, and STLs
python -B tools/guides/build.py --check

# Rebuild all interactive guides (HTML + PDF + canonical ZIP)
python -B tools/guides/build.py --all

# Rebuild a single guide without regenerating PDF
python -B tools/guides/build.py freemocap-camera-cube-enclosure --no-pdf
```
