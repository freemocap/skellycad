# R020 smooth twist-in hanger

Removes the cable pocket and all retaining nubs from R019, restoring the smooth,
solid rounded stem. The supplied twist-in head, compact 24 x 22 x 3.5 mm mounting
block, 30 mm drop and cold-shoe interface remain unchanged. Previous revisions
and the original supplied STL are preserved.

Use [R019 assembly and build guidance](../r019-twist-in-shoe-hanger/README.md),
with this revision's `build.py`, `prepare_final.py`, `finalize.py` and
`review.FCMacro`. Run the first three stages in order before printing.
The cold-shoe entry still requires an M3 x 35 retaining bolt and locking nut;
no rail mounting screws are needed. Integrated rail fit and load capacity
remain unverified.

- [Print STL](../../../../generated/enclosure/r020-smooth-twist-in-hanger/short-shoe-hanger-r020.stl)
- [FreeCAD](../../../../generated/enclosure/r020-smooth-twist-in-hanger/short-shoe-hanger-r020.FCStd)
- [Validation](../../../../generated/enclosure/r020-smooth-twist-in-hanger/validation.json)

Validation covers the nominal shoe and bolt geometry, preserved twist-head
volume, one watertight printable body, native save/reopen and STEP roundtrip.
The review macro preserves the previous R019 desktop state before closing its
review tab. Unrelated documents are left untouched.
