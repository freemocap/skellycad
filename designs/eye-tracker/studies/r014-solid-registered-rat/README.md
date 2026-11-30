# Solid derivative of registered R14 rat anatomy

This study implements the user's explicit correction that the rat skull must be a solid printable version of the preserved registered anatomy. It supersedes the unsolidified rat in R013 while preserving that checkpoint.

Read the [release record](../../../../releases/eye-tracker/four-model-project/r014/README.md). Run `topology.py`, `solid.py`, `build.py`, `verify.py`, then `preview.py` with `tools/cad/.venv/Scripts/python.exe` from the repository root. Source arrays and their native checkpoint hash are retained under `generated/eye-tracker/body-registration/r013`; topology and connector reports are under `r014`. `probe.py` records a rejected FreeCAD mesh-repair experiment; its output is not used. `check_slice.py` checks a separately generated Snapmaker Orca CLI slice with automatic arrangement and orientation disabled.
