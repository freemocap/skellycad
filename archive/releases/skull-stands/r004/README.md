# R004 detachable skull stands

Print one base and one stem for each species, in millimeters at 100% scale. The stem includes its fitted cradle. Both STL print parts have their lowest point at Z=0. The FreeCAD assemblies retain their installed coordinates and show the complete skull, stand, ballast, caps and reference hardware.

| Stand | Base | Stem with cradle | Nickel caps |
| --- | --- | --- | --- |
| Mouse | [mouse-base.stl](mouse-base.stl) | [mouse-stem.stl](mouse-stem.stl) | 2 |
| Rat | [rat-base.stl](rat-base.stl) | [rat-stem.stl](rat-stem.stl) | 4 |

Use the common [nickel-pocket-cap.stl](nickel-pocket-cap.stl). Pocket dimensions and coin capacity remain R003: two nickels per pocket, four coins for mouse and eight for rat. Caps are recessed clearance-fit glue-in parts. [@usmintNickelSpecifications]

Each stand requires one **M2.5 x 25 mm socket-head cap screw** and one **M2.5 DIN 934 hex nut**, 5 mm across flats and 2 mm nominal thickness. Screw length is measured from beneath the head. This design uses a 4.5 mm maximum head diameter and 2.5 mm maximum head height; a 2 mm hex key fits that drive. [@westfieldM25Nut; @westfieldSocketCapDimensions]

1. Clear print supports from the stem socket, nut-loading slot and screw passage. Inspect the angled head seat in the base.
2. Slide the nut into the side slot in the lower stem, with its hole aligned to the angled screw passage. The parallel flats prevent rotation. Hold it in place until the screw engages; it is removable through this slot when unfastened.
3. Seat the stem on the base's rectangular key. The 15 x 6 x 3 mm key has 0.20 mm per-side socket clearance and 0.20 mm top clearance, allowing the broad stem foot to bear on the base.
4. Insert the 25 mm screw from underneath along the passage, which leans 25 degrees toward the rear stem. Tighten gently until seated. No washer is included in this stack. The model provides 2 mm nominal nut engagement and 1.5 mm tip projection beyond the nut.
5. Install two nickels in each pocket and glue the caps into their seats. Keep glue out of the screw passage. Remove the skull before unscrewing or moving the stand.

Base and stem meshes each reopen watertight, consistently wound and connected. Hardware, nickel stacks and caps have no positive-volume collision with the assembled stand. Sampled stem extraction and nut insertion paths clear. The screw head stays above the table plane. Cradle contact checks match R003. These are geometry checks; printer tolerances, tightening, retention and physical load capacity remain untested. Inspect support requirements in the slicer, especially for the curved stem, cradle, angled passages and nut slot.

The R003 stem-only finite-element comparison assumed a fully clamped foot. It does **not** validate the R004 screw joint, preload, nut-slot strength or layer adhesion. No new stiffness improvement is claimed. The existing broad flares and skull seating geometry are preserved.

[Actual exploded and section views](../../../generated/skull-stands/r004/joint-preview.png) | [Mouse complete native assembly](../../../generated/skull-stands/r004/mouse-skull-stand.FCStd) | [Rat complete native assembly](../../../generated/skull-stands/r004/rat-skull-stand.FCStd)

Source: designs/skull-stands/src/build.py. Parent meshes and skull poses: generated/skull-stands/r003. Prior source preserved in designs/skull-stands/history/r003. The generated assembly-reference meshes are for inspection, not a combined print. Hardware references show nominal envelopes, not modeled helical threads.
