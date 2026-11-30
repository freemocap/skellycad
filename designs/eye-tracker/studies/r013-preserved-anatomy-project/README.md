# Preserved registered anatomy project

[Corrected release and evidence](../../../../releases/eye-tracker/four-model-project/r013/README.md)

Run `extract.py` with the pinned FreeCAD Python. It opens the hash-verified R14 checkpoint read-only, reads `ExistingSkull`, `LeftSclera`, `LeftCornea`, `RightSclera` and `RightCornea` topology, writes NPZ arrays and provenance, then closes the document without saving. It verifies the native hash again afterward.

Run `build.py`, `verify.py` and `preview.py` with the CAD tooling Python. The builder preserves both R012 full-body models, restores all four mouse skull parts from R23, and inserts exact R14 rat anatomy with the original base plate. The verifier compares all 16 saved 3MF meshes against their expected exact arrays. The preview renders the actual meshes without simplification.

Do not run the copied `check_slice.py` as evidence unless a new R013-specific slice is explicitly produced and reviewed. R013 is a geometry-preserving project, not a repaired print derivative. Open surfaces in the rat skull must not trigger any silent reconstruction or fused connections. Keep anatomy and fabrication supports separate.
