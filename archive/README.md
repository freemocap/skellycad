# SkellyCAD Archive

This directory preserves historical hardware designs, pre-cleanup migration
archives, superseded planning documents, one-off scripts, and supplied
attachments so nothing useful is lost while active `designs/`, `docs/`, and
`tools/` stay clean and OSHWA-compliant.

## Contents

| Folder | What is preserved | Why it lives here |
| --- | --- | --- |
| [designs/mouse-hats/](designs/mouse-hats/README.md) | Historical Mouse Hats CAD/Blender collection and replay inputs | Legacy multi-folder history; superseded by `designs/eye-tracker/mouse/`. |
| [designs/og0tc/](designs/og0tc/README.md) | Earlier OG0TC / OC0TC camera concepts | Superseded by `designs/cameras/ov9281/`. |
| [designs/pupil-core-eye-inherited/](designs/pupil-core-eye-inherited/README.md) | Approximate Pupil fit envelope used by historical R10/rat checkpoints | Preserved for backward-compatible replay via `shared.paths.repository_path`; new work uses `designs/cameras/pupil-core-eye/`. |
| [migrations/](migrations/README.md) | Original playground import archive (`playground-artifacts.zip`) and 2026-10-31 cleanup retention volumes (`repo-cleanup-2026-10-31/`) | ~10 GB of frozen Git LFS replay archives; separated from living `docs/`. |
| [docs/](docs/) | Historical organization proposals (`repository-organization.md`, `2026-11-10-model-organization-proposal.md`) | Superseded by [docs/oshwa-standard.md](../docs/oshwa-standard.md). |
| [tools/camera-packaging/](tools/camera-packaging/) | One-off OV9281/Pupil board chip, interlock, and thickness packaging scripts | Historical camera study scripts; kept out of core `tools/cad/`. |
| [tools/clear-writing-v1/](tools/clear-writing-v1/) | Preserved technical-writing skill bundle (`clear-writing-v1.zip`) | Tooling bundle; skills live under `.agents/skills/`, kept out of hardware `releases/`. |
| [releases/anatomy-prints/](releases/anatomy-prints/) | Multi-color Snapmaker U1 animal/skull print iterations (`four-model-project/`, `full-body/`, `mouse-r023/`) | Internal anatomical print models and reference atlas derivatives; separated from external hardware `releases/`. |
| [releases/skull-stands/](releases/skull-stands/) | Historical skull display stand print packets (`r001`–`r008`) | Active `r008` exports live in `designs/skull-stands/exports/`; kept out of product `releases/`. |
| [releases/charuco-frame/](releases/charuco-frame/) | Historical ChArUco board frame fit-test kits (`r002`–`r004`) | Active `r004` exports live in `designs/charuco-frame/exports/`; kept out of product `releases/`. |
| [releases/rat-w06-print-in-place-v2-raw/](releases/rat-w06-print-in-place-v2-raw/) | Raw pre-standardization Rat W06 print-in-place staging files (`.FCStd`, legacy `.zip`) | Superseded by the clean release package at `releases/eye-tracker/freemocap-eye-world-rodent-eye-tracker/`. |
| [releases/2026-12-draft-unified-guides/](releases/2026-12-draft-unified-guides/) | Draft multi-animal and integrated system guide experiments (`freemocap-rodent-eye-tracker`, `freemocap-integrated-eye-body-system`, `extract_eye_tracker_scenes.py`) | Deferred out of `releases/` while keeping the proven standalone Mouse Monocular and Camera Cube Enclosure guides intact. |
| [enclosure/superseded-corner-exports/](enclosure/superseded-corner-exports/) | Retired enclosure binary exports (`R066`, `R067` single-material corners, and `R068`–`R073` intermediate multi-material iterations) | Superseded by active multi-material `R074` corners and `R075` mid-rail/crossbar exports in `designs/enclosure/exports/`. |
| [enclosure/superseded-release-stls/](enclosure/superseded-release-stls/) | Retired single-material enclosure release STLs (`corner-3way-6screw.stl`, `corner-outer-cap-concept.stl`, `r057-midrail-corner.stl`, `r060-crossbar-wrap.stl`) | Superseded by multi-material `R074` + `R075` STLs and Snapmaker U1 `.3mf` plates in `releases/enclosure/freemocap-camera-cube-enclosure/`. |
| [attachments/](attachments/) | Five supplied `.jpg` images originally stored in root `.codex-attachments/` and `.codex-remote-attachments/` | Preserved out of hidden tool-specific root folders. |

## Replaying archived builders

Historical pre-cleanup scripts still run in isolated workspaces through the
maintained replay tools:

```powershell
python -B tools/migration/replay_cleanup.py prepare --name review
python -B tools/migration/replay_cleanup.py run --name review --runtime freecad --script designs/eye-tracker/mouse/build.py
```

For legacy Mouse Hats / CAD Foundations generated inputs, run:

```powershell
python -B tools/migration/restore_legacy.py --prefix generated/mouse-hats/
```
