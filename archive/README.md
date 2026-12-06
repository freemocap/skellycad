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
