# Adult mouse and rat body fit R002

The user selected Topo di Strada for the mouse and Street rat for the rat. This revision fits their external surfaces around the checkpoint skulls and eyes. Each FreeCAD document contains the fitted body, skull, two sclerae, two corneas and native base plate in their common assembly frame. Hide the body to inspect the bones or set body transparency to see both. Original sculpt paths and hashes are in the [registration inventory](../r001-body-registration/registrations.json).

[Mouse FreeCAD document](../../../../generated/eye-tracker/body-registration/r002/mouse-adult-fit.FCStd) · [Rat FreeCAD document](../../../../generated/eye-tracker/body-registration/r002/rat-adult-fit.FCStd) · [Whole animals and mounts](fitted-bodies.png) · [Midline sections](midline.png) · [Plate exposure maps](plate-height.png)

## Dimensions and evidence

The length is the straight nose-tip to tail-base chord in the sculpt's side view. We snapped the R001 tail-root estimate to a nearby surface vertex and remeasured both endpoints on the finished triangulation. Picking a different tail-root landmark or changing posture would change the result. The tail beyond the base is excluded.

| Geometry (mm) | Topo mouse | Street rat |
| --- | ---: | ---: |
| Registered sculpt chord, before refit | 53.92 | 157.77 |
| Adult comparison target | 86.0 | 231.0 |
| Finished body chord | 86.09 | 231.08 |
| Finished nose ahead of anterior skull proxy | 2.27 | 4.73 |
| Smallest grid-based skin margin at a skull vertex | 0.97 | 1.17 |
| Upper plate height above modeled scalp, min / median / max | 1.28 / 6.19 / 8.97 | 0.64 / 5.33 / 6.55 |

The mouse target uses the measured mean of 10-week C57BL/6J mice (86.0 ± 0.6 mm, mean ± SEM, mixed-sex cohort of 10). A second strain in the same study, 129S1/SvJ, averaged 83.1 ± 0.5 mm at 10 weeks. [@chakraborty2017MouseBodyLength]

The rat target uses the 231 mm mean reported for three-month-old male Long-Evans rats in the laboratory-chow control group. Females on laboratory chow averaged 219 mm. The paper reports 23.1 ± 4 cm for the males in the results text. Only the mean enters this fit. Strain, age, sex and posture of the supplied sculpts are unknown. Agreement with the chosen cohort mean is a design constraint. Independent measurements of girth, limb lengths and tail length are still needed to validate full-body proportions. [@chaudhary2013RatBodyLength]

## Geometry and checks

The fit preserves the R001 rigid skull frame and eye datums. It uses the mouse R19 selected assembly and the rat R43 binocular review assembly. The separate rat monocular R01 species selection was hash-verified. The plate and eyes come directly from their respective hardware checkpoints at global placement.

The mouse nose was extended 2.2 mm along the sculpt's forward direction. The rat retained its original forward muzzle extent before surface reconstruction. The torso extension starts behind the eyes and blends to the selected tail root. The warp allows up to 16% lateral and 14% vertical adjustment as modeling choices. Voxel reconstruction combines the exterior with a padded skull envelope and cuts an outward opening over each cornea. The padding (1.05 mm mouse, 1.9 mm rat) is an engineering allowance. No scalp thickness was measured. Voxel pitches of 0.22 and 0.44 mm limit fine surface detail.

Each finished exterior is a single closed mesh. All 42,268 mouse and 51,835 rat skull vertices fell inside their fitted volumetric envelopes. These sampled distances use an interpolated grid; continuous triangle-to-triangle clearance has not been certified. All four outward rays from the corneal apices cleared the body. The exterior encloses the skull and parts of the eyes. A material-partitioned print still requires internal cavities and interface checks.

The plate plots measure the dorsal difference between the topmost plate and scalp intersections at 0.2 mm grid spacing. All 2,135 mouse and 2,111 rat paired samples show exposed upper plate. Relative to bregma, the mouse plate spans −6.27 to +5.79 mm anteriorly and the rat spans −2.48 to +9.17 mm. Both extend about 5 mm to either side. The midline cuts show the tapered lower stock entering the skull, as inherited from the assembly. Upper plate exposure, screw access, skull seating and physical fit are separate observations. See the [mouse](mouse-validation.json) and [rat](rat-validation.json) measurements.

## Reproduce the study

From the repository root, set the study directory to designs/eye-tracker/studies/r002-adult-body-fit. The input paths in the R001 inventory must resolve to the hash-matched supplied sculpts.

1. Run prepare_refs.py with the pinned FreeCAD Python, then prepare_bodies.py with the CAD tools virtual environment. These scripts reconstruct the registered inputs in generated/eye-tracker/body-registration/r002/inputs.
2. Run fit.py with the CAD tools virtual environment to generate the body meshes and endpoint checks. Run review.py and section.py in that environment for the plots, source-frame measurements and validation records.
3. Run native.py with the pinned FreeCAD Python to save, check, reopen and close the native documents. Native review files and the intermediate meshes live under generated/eye-tracker/body-registration/r002.

The full-size models are working review assets. Source redistribution rights have not been established.
