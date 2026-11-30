# Street rat face repair R007

The user requested a recognizable natural-looking rat and rejected the distorted face of R006. This aesthetic revision removes the obsolete sculpted eye bulge, fairs the cheeks and lower muzzle, and adds shallow nostrils and oval eye surrounds. It retains the Street rat body, ears and curled tail. It is a review candidate; appearance and physical fit remain subject to review.

[Actual mesh views](../../../../generated/eye-tracker/body-registration/r007/r007-review.png) · [Complete native assembly](../../../../generated/eye-tracker/body-registration/r007/rat-face-repair.FCStd) · [Four-color U1 project](../../../../releases/eye-tracker/full-body/r007/rat-four-material-U1.3mf) · [Geometry validation](../../../../releases/eye-tracker/full-body/r007/validation.json)

R006 is the preserved parent. Its representative length and volume targets are inherited, with the same limitations described in its [evidence record](../r006-rat-length-volume/README.md). These are composite design targets, not a validated standard specimen. This face revision introduces no new anatomical measurements or external research claims.

The skull, eye geometry and raised base plate remain fixed. The working plate retains a 2.4045 mm vertical clearance bound and 2.30 mm conservative spatial clearance bound. All 51,835 skull vertices pass ray-parity containment in the restored animal envelope. This sampled test does not establish continuous triangle clearance or biological accuracy. The cosmetic eye openings are a design choice.

The four material solids remain gray body, red plate, white sclera and black pupil. They pass manifold and pairwise volume-overlap checks and form one connected assembly. The length remains 225 mm; the closed animal envelope is 367 cm3, including the skin region occupied by embedded plate stock and excluding hardware above the skin. A 0.4184% posterior lateral correction offsets the removed facial volume while preserving length and height. All coordinates and the 3MF model unit are millimeters.

Run `build.py` and `render.py r007` with the CAD tooling Python, then `native.py` with the pinned FreeCAD Python. The native export simplifies surfaces by at most 0.002 mm. FreeCAD still reports non-solid mesh seams after its STL import: this native assembly is for visualization only. It was saved, ZIP-checked, reopened and closed. The indexed topology is retained in `native-topology.npz` for further native-import work.

The 3MF retains the existing U1 profile and exact eye/plate meshes. All four parts were read back from the saved 3MF and passed watertightness, consistent winding and manifold-conversion checks. R007 has not yet been sliced or physically printed; do not transfer the R006 slice validation to it.
