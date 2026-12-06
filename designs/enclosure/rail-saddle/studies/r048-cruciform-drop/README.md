# One-piece cruciform camera drop

R048 carries the R045 wide rail saddle, jaw and 50 mm drop forward. The user selected a shaped cross-section after rejecting the windowed R046 cage. Four exterior flutes form intersecting lengthwise ribs around the central sight bore. They taper out at the camera receiver and where the post joins the gusset. The 100 mm saddle and tapered camera shoe use the R045 hardware.

Print saddle-arm.stl and swing-jaw.stl together. A previously printed R045 jaw also fits the matching 80 mm latch pattern. The build macro checks each part as one valid solid, sweeps the jaw through 105 degrees and exports the review assembly. Run verify_mesh.py using the CAD virtual environment before slicing.

## Evidence and recovery

The R048 arm mesh occupies 92.49 cm³. R045 occupies 114.46 cm³. The cross-section at a print height of 34 mm measures 252.94 mm² compared with 801.00 mm². section.py uses the actual STLs. These are geometric volumes; sliced filament consumption depends on walls and infill.

Run loads.py for six linear static lower-shoe load cases, plot_stress.py for the stress envelopes, and compare.py for comparison with the R045 result directories. With rigid upper rail pads and isotropic E = 2000 MPa, downward travel at 5 N is 0.493 mm versus 0.492 mm for R045. Worst-direction travel is 0.752 versus 0.746 mm. Worst fitted shoe tilt under 50 N·mm is 0.110 versus 0.100 degrees. Print failure, creep and rail grip require bench testing.

The source and build products are in designs/enclosure/studies/r048-cruciform-drop and generated/enclosure/r048-cruciform-drop in the skellycad main checkout. Recover the flute dimensions and exact sight datum from build.FCMacro. Use the R045 study for the solid comparison and fixture rationale.
