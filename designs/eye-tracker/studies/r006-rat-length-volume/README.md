# Representative laboratory rat length and volume R006

[Four-color print](../../../../releases/eye-tracker/full-body/r006/rat-four-material-U1.3mf) · [Full FreeCAD anatomy](../../../../generated/eye-tracker/body-registration/r006/rat-length-volume.FCStd) · [Before and after at the same scale](../../../../releases/eye-tracker/full-body/r006/before-after.png) · [Numeric validation](../../../../releases/eye-tracker/full-body/r006/validation.json)

The user requested a standard laboratory rat constrained in length and volume after reviewing the overly bulky R005. R006 uses an explicit representative target of 225 mm nose to tail root and 367 cubic centimeters of enclosed animal volume. The volume includes skin, eyes, limbs and tail. It excludes the base plate and has no dependence on slicer infill.

## Evidence and target status

The midpoint of the previously reviewed three-month adult laboratory-chow Long-Evans means (231 mm male and 219 mm female) supplies the 225 mm design target. These means do not establish a population median. [@chaudhary2013RatBodyLength]

Hohl et al. measured water-displacement volumes in five male Wistar rats, ages 58–120 days and masses 297.87–420.07 g. Their Table 4 nonanesthetized means were 289.9, 334.3, 409.5, 367.1 and 367.0 ml. The median across those five means is 367.0 ml. Each individual mean summarizes 18 readings. The animals were submerged with their muzzles above water, so the measurement omits a small muzzle region. R006 uses 367 ml as a representative external-volume target. It is a sample median from a small methodological study, with a different stock from the length reference. It does not establish a universal standard laboratory rat or a validated individual phenotype. [@hohl2007RatBodyVolume]

## Implementation and checks

The earlier straight animal envelope measured 499.807 cubic centimeters when the body and eye exteriors were united. The torso is refitted behind local sculpt Y = −30 mm, using a smooth transition. A solved transverse factor of 0.820375 reduces posterior width and height. A separate longitudinal shift achieves the 225 mm endpoint chord. The tail is curled using the R005 34 mm radius after that shift. The target envelope measures 367.000 cubic centimeters from signed triangle volumes.

The skull and all four anatomical eye meshes passed exact vertex-invariance checks under the deformation. The native raised plate lies entirely in the fixed region. Its conservative working-feature vertical clearance over the fitted skin is still 2.4302 mm. The four printable volumes passed manifold conversion and pairwise overlap checks, with one union component larger than 0.001 cubic millimeters. The native full-body document passed ZIP, reopening, solid-body and valid-baseplate checks and was closed.

The target volume constrains total bulk; it does not independently validate detailed tissue distribution or limb proportions. The lower trunk was deformed to meet the chosen representative dimensions while preserving the anatomical head frame. The frozen R005 remains available as the parent study.

Run refit.py using the CAD tooling Python, native.py using the pinned FreeCAD Python, and preview.py or compare.py using the CAD tooling Python. The build reads the hash-verified R004 3MF to retain exact four-color interfaces. The output project is in millimeters at 100% print scale. Its saved footprint is 203.33 × 204.47 mm and its height is 62.91 mm.

The Snapmaker Orca 2.4.1 slice used all four tools. Extruding path endpoints fit within the U1 bed. Estimated material is 122.01 g and time is 6 h 39 min. The inherited exclusion-triangle diagnostic remains in the slicer log. Physical printing is pending. The bibliography checker passed with 217 references and zero errors, and all eight bibliography tests passed.
