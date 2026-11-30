# Four-model project builder

[Delivery project and validation](../../../../releases/eye-tracker/four-model-project/r011/README.md)

Run `build.py`, `verify.py` and `preview.py` with the CAD tooling Python. The builder preserves the full mouse R004, full rat R009 and connected-jaw mouse R23, creates a separate repaired rat skull print derivative in the R010 overlay frame, and assigns all four assemblies to one plate. The input references and material assignments are recorded in the release validation file.

Slice the saved 3MF in Snapmaker Orca with `--arrange 0 --orient 0 --slice 0`, a task-owned `--datadir`, and output directory `generated/eye-tracker/body-registration/r011/slice-exact`. Run `check_slice.py` after the slicer exits successfully. It checks that all four named objects and all four tools occur, and verifies deposited path endpoints against the U1 bed. Slicer logs are retained alongside the output. Do not substitute the first auto-arranged trial slice for the saved-layout check.

The preview renders actual project meshes, with display-only decimation for responsiveness. No FreeCAD documents are opened or modified by these builders.
