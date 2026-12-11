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
3. **Standalone Product Family ("Eye / Body / Both"):**
   - **Body Tracking** (`freemocap-camera-cube-enclosure`): standalone Three.js
     PBR workbench for the 5-camera 17-rail 2020 cube.
   - **Eye Tracking** (`freemocap-rodent-eye-tracker` + per-variant STL packs):
     standalone Three.js PBR workbench with swappable tracker configurations
     (Monocular Mouse `R19`, Binocular Dual-Eye Rat `R43`, Eye + World Rat
     `W06`), swappable animal/skull models (Mouse vs. Rat), and swappable camera
     modules (Pupil Core `R08` and custom `OV9281 R11`).
   - **Integrated ("Both")** (`freemocap-integrated-eye-body-system`): standalone
     Eye + Body combined system guide composing the 5-camera cube and swappable
     rodent eye trackers with overhead tether clearance and IR coexistence notes.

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
