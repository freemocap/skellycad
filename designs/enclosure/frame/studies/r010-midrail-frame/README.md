# R010: half-height rails and flat top-crossbar plates

R010 adds four 500 mm side rails to R009 and replaces the two hanging
crossbar brackets with flat T plates on the upper faces. The crossbar still
needs a connection; it is not mechanically secured merely by touching the rails.

The R009 upright-style bracket was unsuitable at the crossbar: one hole was
positioned beyond the supporting rail's side face. R009's solid contact and
interference checks did not detect this fastener-registration error. R010 adds
an explicit check that all 54 bolt positions register on a member's flat slot
centerline and remain at least 6 mm from a cut end. Use R010's T plates for the
crossbar, not the R009 hanging brackets. Historical files remain unchanged.

## Layout and quantities

- 17 pieces of 500 mm extrusion: four uprights, twelve perimeter rails and
  one overhead crossbar. Seven of the user's 24 pieces remain unused.
- Midrail centers are 250 mm above the extrusion base: halfway up the 500 mm
  frame. With a nominal floor at Z=20, this is 230 mm above that floor.
- 24 reusable L-brackets connect perimeter-rail ends to uprights.
- Two flat T plates connect the overhead crossbar to opposing top rails.
- 54 bolt/T-nut assemblies secure the frame: 48 for L-brackets and six for
  T plates. This is four more than the purchased 50, before camera mounts.

The extrusion envelope remains 540 by 540 by 500 mm. Plates project 6 mm
above it, so the assembled outer height is 506 mm. The nominal clear frame
opening remains 500 by 500 by 460 mm before brackets, floor and accessories.
Camera optical centers are not specified by the midrail height: a later mount
must place each lens at the desired height above the floor.

The earlier R007/R008 comparison found improved four-view floor coverage at
midpoints (93.15% to 98.16%) but reduced five-view lower-200-mm overlap
(53.27% to 28.33%). Those were ideal optics in the older taller frame; they
are not coverage results for R010. No cameras or frustums are added here.

## Print trial and review

L-bracket and five fit coupons retain R009 dimensions. The new T plate is
72 mm across, 55 mm overall along its stem, and 6 mm thick. Its three 5.5 mm
bores have 10 mm head recesses and provisional 2.5 mm seats. It prints flat,
without locating ribs; the three separated fasteners establish registration.
These are trial dimensions, not demonstrated screw engagement or load ratings.
Use the R009 physical fit procedure before producing a batch. M5 by 8 mm
screws may require replacement after actual engagement checks.

Source is adapted from `../r009-printed-joints/build.py`; no prior native
checkpoint is modified. Build with the pinned FreeCAD Python in a separate
process and isolated profile, following `docs/development.md`. Require
`validation.json` status `pass`. Do not rebuild over a review with user edits.

Outputs under `generated/enclosure/r010-midrail-frame/`:

- `midrail-frame-r010.FCStd`: 17-member frame, 24 L-brackets and two T plates.
- `joint-fit-trials-r010.FCStd`: seven first-print parts, including the T plate.
- Individual STLs, `assembly.png`, `fit-trials.png`, and `validation.json`.

Validation covers single-solid geometry, frame envelope, two-member contact
for every joint, interference, nominal bolt-to-slot registration, closed STL
meshes, and native ZIP/reopen checks. Supplier slot internals remain illustrative.
Physical fit, strength, racking, screw engagement and camera clearance remain
unverified. The opening macro preserves unrelated desktop work.
