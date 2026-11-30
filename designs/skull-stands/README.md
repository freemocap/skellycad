# Printed skull display stands

Current candidate: **R008**, with the full lower foot seated 4 mm into a matching base pocket. Bases are 12 mm thick, with 0.25 mm pocket clearance per side and 2.4 mm remaining above nickel cavities. The former raised key is removed. Skull height, side-loading nut and sideways stem print orientation are preserved. Insert the nut before seating the foot.

[Print files and assembly](../../releases/skull-stands/r008/README.md) | [Pocket and section views](../../generated/skull-stands/r008/joint-preview.png)

Mesh, clearance and native-file checks pass; physical fit, slicing and joint strength remain untested. Current scripts target R008; prior revisions remain preserved.

## Preserved R007 record


Previous candidate: **R007**. Nut access is on the side as requested for printing. Stem STLs are already laid on their opposite side with the nut slot facing up; their screw passages have teardrop crowns facing print-up. The low nut, M2.5 x 12 mm screw, locating key and ballast layout remain.

[Print package and instructions](../../releases/skull-stands/r007/README.md) | [Actual geometry and print orientation](../../generated/skull-stands/r007/joint-preview.png)

Geometry checks pass. The curved underside and cradle may still require local supports; slicing, print fit and orientation-dependent strength remain untested. Current build/preview/native/contact scripts target R007. Previous revisions are retained.

## Preserved R006 record


Previous candidate: **R006**. The low captured nut loads from the back, opposite the skull muzzle. Front and side display surfaces are closed. Both use the vertical M2.5 x 12 mm screw from underneath. The mouse nickel pockets moved laterally to clear the rearward screw; coin capacity is unchanged.

[Print files and assembly](../../releases/skull-stands/r006/README.md) | [Actual geometry](../../generated/skull-stands/r006/joint-preview.png)

Geometry and native-file checks pass; physical print quality and strength remain untested. Current source targets R006; prior revisions and the R003 load study are preserved.

## Preserved R005 record


Previous candidate: **R005**, with the captured nut lowered into the flared foot and a straight vertical **M2.5 x 12 mm** screw. The nut sits 2.5 mm above the rat base and 3.5 mm above the mouse base. R004 was rejected because its nut was too high and its angled passage complicated printing.

[Print files and assembly](../../releases/skull-stands/r005/README.md) | [Actual model views](../../generated/skull-stands/r005/joint-preview.png)

The joint uses vertical bores and a horizontal 5.3 mm-wide nut-slot bridge. Print parts are grounded in millimeters. Mesh, clearance and native-file checks pass; slicing, print quality and physical joint strength remain untested. Current build, preview, native and contact scripts target R005. Load-study scripts still reference the preserved R003 study.

## Preserved R004 record


Previous candidate: **R004**, with separate bases and stems secured by a 25 mm M2.5 socket cap screw and side-loaded captured nut. A rectangular key prevents rotation. Broad R003 flares, nickel pockets, fitted cradles and 75 mm skull height are retained.

[Print files and assembly](../../releases/skull-stands/r004/README.md) | [Exploded and section views](../../generated/skull-stands/r004/joint-preview.png) | [Mouse native assembly](../../generated/skull-stands/r004/mouse-skull-stand.FCStd) | [Rat native assembly](../../generated/skull-stands/r004/rat-skull-stand.FCStd)

The screw leans 25 degrees rearward to connect the central base web to the curved stem without intersecting ballast. Each stand uses one M2.5 x 25 socket cap screw and one 5 mm across-flats, 2 mm thick DIN 934 nut. [@westfieldM25Nut; @westfieldSocketCapDimensions] Separate print STLs use millimeters, each grounded at Z=0. Geometry and native save/reopen checks pass; physical fit remains untested. Prior clamped-stem analysis does not validate the detachable joint.

Current build, preview, native and contact scripts target R004. The load-study scripts still refer to the preserved R003 study; do not rerun them over retained outputs. R003 source is archived under history/r003.

## Preserved R003 record


Prior candidate: **R003**, with pronounced foot and cradle flares and underside nickel ballast pockets. R001 and R002 remain preserved.

[Actual R003 model and underside views](../../generated/skull-stands/r003/stands-preview.png) · [Print files and assembly](../../releases/skull-stands/r003/README.md) · [Mouse native model](../../generated/skull-stands/r003/mouse-skull-stand.FCStd) · [Rat native model](../../generated/skull-stands/r003/rat-skull-stand.FCStd)

The mouse foot is 30 × 14 mm and its top fan is 14 × 10.8 mm. The rat foot is 38 × 18 mm and its top fan is 24 × 19 mm. The narrow waist, original base footprints, fitted cradle and 75 mm skull height remain. The fan blends toward the cradle center and ends at 72.5 mm, inside its lower surface. Source sections are recorded in the generated stem-section JSON files.

The mouse holds four U.S. nickels in two pockets; the rat holds eight in four pockets. Each pocket holds two coins. Official nominal nickel dimensions are diameter 21.21 mm, thickness 1.95 mm and mass 5.00 g. This gives 20 g and 40 g nominal ballast respectively. [@usmintNickelSpecifications]

Pockets are 21.8 mm diameter and 5.6 mm deep with a 22.8 mm diameter, 1.2 mm deep cap seat. Roof thickness is at least 2.4 mm for mouse and 3.4 mm for rat. Each common cap has a 22.5 mm flange and 21.6 mm locating boss. Installed cap bottoms sit 0.2 mm above the base rim. Caps are clearance-fit glue-in parts, not validated snap fits. Print two caps for mouse and four for rat. Modeled two-coin stacks fit without intersecting the base or stem. The native assemblies include separate cap and reference coin-stack meshes; the stand-only STLs do not include them.

Both revised stand meshes and the cap reopened as watertight, consistently wound meshes. Native assembly save/ZIP/reopen/solid/close checks passed. Existing cradle proximity and sampled lift checks remain unchanged. Coin fit, glue retention, pocket-roof printing and physical strength remain untested. The pocket layout preserves a continuous level perimeter for table contact.

The [R003 stem-only load comparison](../../generated/skull-stands/r003/strain-comparison.png) uses the same nominal 1 N vertical resultant and material assumptions as R002, with clamped stem/base interfaces. At 1 mm mesh size, work-conjugate load-point deflection is 0.0681 mm for mouse versus 0.1075 mm in R002 (36.7% lower), and 0.0259 mm for rat versus 0.0436 mm (40.5% lower). The 2 mm runs show the same direction. This analysis isolates the stem and assumes rigid load transfer: it does not validate flex of the newly pocketed bases, coin retention, layer adhesion or physical strength. The explicit modulus 2000 MPa and Poisson ratio 0.35 are assumptions. Shared Ezz strain scales and fixture/load indicators are shown in the plot.

Current scripts under src/ write to generated/skull-stands/r003 and releases/skull-stands/r003. Read validation.json, native-validation.json and load-comparison.json for exact evidence. R002 source was retained under history/r002 before revision. The following older record is retained for source provenance and prior comparison details; its file links refer to earlier revisions.

# Earlier R001/R002 design record

Matching mouse and rat display stands with oval bases, curved rear stems and lift-off cradles. R002 adds modest flares at both stem junctions and remains a fit-trial candidate for the existing printed skulls with connected jaws, at their original millimeter scale. It is not fitted to the full animal bodies.

[Actual model preview](../../generated/skull-stands/r002/stands-preview.png) Â· [Print files](../../releases/skull-stands/r002) Â· [Mouse native assembly](../../generated/skull-stands/r002/mouse-skull-stand.FCStd) Â· [Rat native assembly](../../generated/skull-stands/r002/rat-skull-stand.FCStd)

| Stand | Base footprint | Base thickness | Lowest skull point |
| --- | --- | --- | --- |
| Mouse | 66 Ã— 52 mm | 8 mm | 75 mm above table |
| Rat | 88 Ã— 68 mm | 9 mm | 75 mm above table |

The low oval cradle supports the jaw region and a small raised rear pad supports the braincase. It has no clips, teeth engagement or glue. The sampled lower-envelope surface includes 0.18 mm nominal clearance. The skull may settle slightly below its displayed height. The rear support and nearby jaw-contact regions surround the modeled skull center-of-mass projection; this is a geometric proximity check, not a demonstrated stable seat.

## Inputs and scope

Mouse fit uses the R23 `Skull-and-bridge.stl` with connected mandibles, hash `2057e1ab4cc4a6ea84a520e53cb4ef68c604db09abfa9b3ccce6afc3aff54f69`, copied unchanged into `references/`. See the [mouse print record](../../releases/eye-tracker/mouse/monocular/r023/README.md) for anatomical provenance and limitations. This stand does not include a load case for attached eye-tracker hardware.

Rat fit uses `FusedSkullJaw` exported from the retained `generated/eye-tracker/rat/skull-print-r02/rat-skull-detailed-r02.FCStd`. The current native SHA256 is `51af4171ee13c14424c02eb5a5fb882de14f9a33909fd8f0b71af4eef369dc27`, which differs from the old R02 validation record. The recovered mesh has the recorded 97,618 triangles, matching bounds and 4510.4994 mm3 volume; these checks establish agreement in those metrics, not byte identity. Its retained export hash is in R001 validation. No accepted source was modified. Rat source: scienceminer, Thingiverse 469391, Creative Commons Attribution Share Alike; supplied license retained in `references/LICENSE-rat.txt`.

## Validation and fabrication status

Both stands are single connected watertight meshes. Sampled vertical skull lifts at 0, 0.25, 0.5, 1, 2, 4, 8 and 15 mm have negligible intersection volume. Continuous lift-path clearance is not certified. A 0.25 mm contact grid finds nearby support on both sides of the skull center-of-mass projection, using a 0.6 mm gap threshold.

Simple rigid-body calculations place combined centers of mass inside the bases for a solid skull with either a solid stand or a uniformly quarter-density stand. These calculations assume the skull remains seated and do not model sliding, bump resistance, uneven infill or material stiffness. They are not physical stability tests. A stem-only finite-element comparison is recorded below. No physical print trial has been run.

STLs contain the stand alone. Import in millimeters at 100% scale, with the flat base down. Inspect supports under the cradle and curved stem. The native assemblies include both skull and stand for review; do not print the skull again accidentally. Print a cradle-fit trial before treating these as finished display fixtures. Physical seating, surface finish, release, bump resistance and print strength remain unverified.

Run `src/build.py`, `src/check_contacts.py` and `src/preview.py` with the CAD tooling Python. Run `src/native.py` with the pinned FreeCAD Python. Native files were saved, ZIP-checked, reopened with both meshes solid, and closed. Geometry and contact reports are in `releases/skull-stands/r002/validation.json`; native checks are under `generated/skull-stands/r002/`.


## R002 junction flares and load comparison

R001 remains preserved under generated/ and releases/; its builder snapshot is in history/r001. R002 enlarges stem radius at the bottom by65% and at the top by35%, with quadratic blends over the bottom27% and top20% of stem height. The upper centerline shifts0.8mm toward the cradle center to keep the flare within the seat. Mid-stem radii, bases, cradles, skull placement and75mm display height remain unchanged. Total stand volume increases1.25% for mouse and0.97% for rat.

[Shared-scale strain comparison](../../generated/skull-stands/r002/strain-comparison.png) and [numeric load results](../../generated/skull-stands/r002/load-comparison.json) compare before/after stems under a1N vertical load nominally at the skull centerline. The base junction is clamped, the cradle transfers load rigidly, and a force plus moment is distributed at the upper stem face. Both fixtures use only nodes on the specified horizontal end planes; reaction balance is checked by tools/cad/solid_load_case.py. The native lofts reproduce the25 stem sections using circular rather than96-sided profiles. This is an idealized stem comparison, not a full printed assembly simulation.

At1mm nominal tetrahedron size, effective work-conjugate load-point deflection falls from0.1167 to0.1075mm for mouse (7.9%) and0.0470 to0.0436mm for rat (7.4%). This measure is2×strain-energy/force and includes rotation under the equivalent end moment; it differs from mean vertical motion at the stem face. Runs at2mm show the same improvement direction. Absolute displacement changes with mesh refinement, so do not treat these rounded values as mesh-converged certification. Isotropic modulus2000MPa and Poisson ratio0.35 are explicit modeling assumptions. Layer adhesion, infill, creep, cradle seating and impacts are not modeled. Strain plots share a clipped±500microstrain scale.

To reproduce, run src/load_solids.py with pinned FreeCAD Python. For each species and before/after variant, run tools/cad/solid_load_case.py on the corresponding STEP and case JSON in generated/skull-stands/r002 at sizes2 and1mm, then run src/load_preview.py with CAD tooling Python. Existing source and prior results remain intact. Geometry checks show unchanged base and cradle solids, clear sampled skull lifts, connected watertight stands, and successful native save/reopen/close.
