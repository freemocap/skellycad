# Original Street rat proportions R009

The user approved returning to the original Street rat, keeping its proportions and using approximate overall length and volume. This supersedes the exact composite targets used in R006 and the hand-shaped R007/R008 face and torso. The supplied STL is unchanged on disk; its SHA256 and transform are recorded in the validation file.

[Actual full-model views](../../../../generated/eye-tracker/body-registration/r009/rat-review.png) · [Four-color U1 project](../../../../releases/eye-tracker/full-body/r009/rat-four-material-U1.3mf) · [Native assembly](../../../../generated/eye-tracker/body-registration/r009/rat-original-proportions.FCStd) · [Measurements and validation](../../../../releases/eye-tracker/full-body/r009/validation.json)

The largest connected component of the supplied STL is a closed 56,440-triangle body. Two separate open eye caps and an eight-triangle fragment are omitted. The body is uniformly scaled to a 190 mm side-view chord from the nose to the nearest tail-root surface vertex. The chosen tail-root landmark is approximate. The body, face and limbs retain the source vertices at that uniform scale. Only the distal tail beyond local Y = 120 mm is bent around a 32 mm radius to preserve the requested curled-tail layout. No nostril cuts are added.

The scaled original body has a volume of 448.704 cm3; the curled animal with eye surfaces measures 448.845 cm3. This preserves the sculpt's proportions rather than forcing both 225 mm and 367 cm3. The earlier targets and their cohort limitations remain documented in [R006](../r006-rat-length-volume/README.md). The new choice is an approximate display-model size, not a population median or a validated biological specimen.

Each new eye is a sphere fitted by least squares to the corresponding original sculpt eye cap, radius approximately 4.126 mm. It is partitioned into a white globe and a 2.9 mm diameter black pupil along the prior lateral eye direction. The new eye centers follow the original sculpt. Previous skull-to-eye registration and skull-containment claims do not transfer to this model. The native document contains the four printable material groups and a hidden uncut body reference; it does not imply a validated skull fit.

The red plate retains its dimensions and orientation and is translated to the new scalp location. A conservative expanded-footprint triangle bound gives 2.4 mm vertical and 2.3 mm spatial clearance for the working features. The stock intersects the body by 139.169 mm3. The four material groups have pairwise overlap below 1e-5 mm3 and unite into one connected solid. All four parts were read back from the saved 3MF and passed watertightness, winding and manifold checks.

The 3MF uses millimeters, the Snapmaker U1 0.4 mm profile and the existing gray/red/white/black material assignments. Its oriented bounds are approximately 192.55 × 193.67 × 82.98 mm. This revision has not been sliced or physically printed. Previous revision slice results do not apply.

Run `build.py` and `preview.py` with the CAD tooling Python. Run `native.py` with the pinned FreeCAD Python. Save/reopen results are in `generated/eye-tracker/body-registration/r009/native-validation.json`. R009 is the current full-body visual review; no species hardware selection is promoted.
