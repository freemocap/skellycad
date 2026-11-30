# R019 twist-in cold-shoe hanger

Replaces the R018 two-screw top plate with a rounded 24 x 22 x 3.5 mm block
and the rail-engaging head from the user-supplied `2020 Clip Twist_In M5.stl`.
The original STL is preserved under `references/twist-in-m5-user`, with its
hash and processing provenance. The user reported that this connector fits
and locks in their rails. Integrated hanger fit and load capacity are untested.

The supplied part includes an M5-threaded block. Only its rail head, at source
Y >= 48.925 mm, is reused. Mesh seam repair uses a 0.0001 mm tolerance. The
head is not scaled. Its rail-contact plane is positioned at Z=31.5 mm; the
hanger remains below that plane during rotation. The physical head-to-slot
fit and locking action are inherited from the supplied part, not independently
validated against a complete rail cross-section. Head exposed volume is checked
against the repaired source after union.

Cold-shoe geometry, 30 mm drop, cable channel and rounded retaining bumps follow
R018. Two M5 screws and T-nuts are no longer needed. The shoe entry still needs
an M3 x 35 cross-bolt and locking nut. Insert the head aligned with the slot and
turn the whole unloaded hanger into its retained position, as with the supplied
clip. Attach the camera afterward. Check that the hanger resists reverse rotation
and pull-out before supporting a camera; cable torque may tend to unlock it.

## Rebuild and files

From the repository root, run in order:

1. Run `build.py` with the pinned FreeCAD Python in an isolated GUI profile.
2. Run `prepare_final.py` with `tools/cad/.venv/Scripts/python.exe`.
3. Run `finalize.py` with the pinned FreeCAD Python in the same isolated profile.
4. Use `review.FCMacro` for desktop review after final verification.

The first stage creates the analytic body and temporary exports. The second
simplifies only the body mesh with a 0.01 mm tolerance and uses Manifold to join it to the repaired head; the third replaces the native
review and STEP with the final joined geometry. Do not print stage-one output.
The native file retains the analytic body hidden and shows the combined faceted
solid. This avoids the FreeCAD boolean dropping the supplied mesh-derived head.

- [Print STL](../../../../generated/enclosure/r019-twist-in-shoe-hanger/short-shoe-hanger-r019.stl)
- [FreeCAD](../../../../generated/enclosure/r019-twist-in-shoe-hanger/short-shoe-hanger-r019.FCStd)
- [STEP](../../../../generated/enclosure/r019-twist-in-shoe-hanger/short-shoe-hanger-r019.step)
- [Validation](../../../../generated/enclosure/r019-twist-in-shoe-hanger/validation.json)

Checks cover existing shoe/cable geometry, body clearance below the rail plane,
head volume preservation and one watertight, consistently wound printable body.
Native/STEP verification is recorded separately in the final validation report.
The supplied STL has no license metadata; retained for this requested adaptation.
Support cleanup must preserve the twist-head surfaces. Physical fit remains the
next check; no strength rating is claimed.
