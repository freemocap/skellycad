# R022 corner edge treatment

Revision of [R021](../r021-four-tongue-corner/README.md); all four arms still
project 15 mm. R021's hardware, provisional slot dimensions and print-trial
instructions apply. This is not yet a physically validated fit.

## Edge decisions

| Location | Treatment | Purpose |
| --- | --- | --- |
| Cap edges | 0.65 mm radius | Remove exposed sharp edges |
| Tongue neck | 0.25 mm radius | Smooth slot-mouth contact |
| Retaining head | 0.35 mm radius | Ease contact without removing the shoulders |
| Distal head sides and underside | 0.8 mm axial taper, 0.8 mm reduction at tip | Provide insertion lead-ins |
| M3 pilot entrance | 0.25 mm deep, 45-degree chamfer | Ease tapping start |
| Arm roots at the rail seat | No added outward blend | Preserve seating clearance |

A trial 0.2 mm outward root fillet intersected the upright rail envelope. It was
rejected. Blanket filleting is inappropriate at this mating interface. Existing
component edge radii remain; roots are not claimed to be fully blended or load
qualified. Larger root reinforcement would require a different seating geometry.

The 4.8 mm neck has 0.23 mm nominal clearance per side in the assumed 5.26 mm
slot mouth. The 7 mm head has 0.16 mm per side in the simplified 7.32 mm cavity.
These are CAD clearances, not measured printer or extrusion tolerances. The
actual curved profile still needs the coupon trial described in R021.

## Validation and outputs

Run `build.py` with the pinned FreeCAD Python, using an isolated user profile.
Outputs are in `generated/enclosure/r022-corner-edge-treatment/`:

- `four-tongue-corner-r022.FCStd`, `.stl`, `.step`.
- `slot-fit-coupon-r022.stl`, `.step`, with the same updated tip treatment.
- `corner-assembly-r022.FCStd`, showing simplified translucent rails.
- `validation.json`, `mesh-validation.json`, and `review.png`.

Checks passed: one valid solid; STEP volume round trip; saved native ZIP integrity
and reopened geometry; watertight, consistently wound single-body print meshes;
zero rail penetration at the seated position. Each tongue also passed axial
clearance checks at 0, 5, 15 and 30 mm translations, and contacted the simplified
retaining lips after 0.5 mm outward movement without penetration. The movement
checks exercise individual tongue interfaces, not simultaneous rigid assembly
motion. They do not establish the actual rail fit, clamp force or fatigue life.

`review.FCMacro` opens the saved current part. The prior R021 desktop document
was saved separately before closure; unrelated user documents were preserved.
