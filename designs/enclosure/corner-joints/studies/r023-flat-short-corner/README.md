# R023 flat short corner

Replaces R022 for review following the user's correction: the cap and horizontal
tongues must rest on one flat plane, arms must be shorter, and tips must taper
smoothly into the channels. Previous revisions are preserved.

The cap is now 20 x 20 x 4.5 mm. Its bottom and the flat bearing portions of both
horizontal tongues lie at Z=0. Nothing projects below that plane. Rounded outer
edges and upward-curving tips do not remove the broad flat bearing surfaces.
All four tongues project 10 mm beyond their seating planes. Their final 4 mm
use an ellipsoidal guide nose, narrowing in width and depth to a rounded tip.
The seated section remains a 4.8 mm neck, 7 mm retaining head and 4.5 mm depth.
The upright seating plane is Z=4.5; upright tips reach Z=14.5.

Four 2.5 mm pilot holes with 0.25 mm entrance chamfers require tapping M3 x 0.5
after printing. Hole centres are 4 mm beyond the mating rail ends, ahead of the
cap and behind the taper. M3 x 6 set screws remain trial hardware. Existing
M5 screws do not fit. This is a printed fit prototype, not load-qualified hardware.

Print `slot-fit-coupon-r023.stl` first, flat bottom on the bed, then check sliding
and gentle screw retention in the actual rail. Print the full corner with Z=0
on the bed and upright tongues vertical. Inspect the slicer's support needs at
the retaining-head shoulders. The cap no longer needs support to bridge above
the tongue bottoms. Actual slot fit remains provisional; R021 documents the
simplified profile assumptions and screw-tapping trial procedure.

## Outputs and checks

`build.py` uses the pinned FreeCAD Python in a hidden isolated profile. Output:
`generated/enclosure/r023-flat-short-corner/`.

- `four-tongue-corner-r023.FCStd`, `.stl`, `.step`: full part.
- `slot-fit-coupon-r023.stl`, `.step`: updated matching interface trial.
- `corner-assembly-r023.FCStd`: simplified rail seating model.
- `validation.json`, `mesh-validation.json`, `review.png`, `underside.png`.

Checks passed: valid single solid, native ZIP integrity and reopened shapes,
watertight consistently wound single-body STL, mesh minimum Z=0, no solid volume
below Z=0, and more than 300 square mm of coplanar bottom faces. Simplified rail
collision, sampled axial sliding and individual retaining-lip contact checks
also passed. STEP volume relative differences were 2.36e-6 for the part and
3.86e-6 for the coupon, within the 1e-5 limit used for these spline surfaces.
Untrimmed spline bounding boxes can extend beyond the actual solid; use mesh
bounds and the solid-plane intersection tests for the flat-bottom check.

The full-frame clear volume is not established by this local connector. R022's
rejected outward root blends remain excluded because they collide with rail
seating surfaces. Physical fit and mechanical strength still require testing.
