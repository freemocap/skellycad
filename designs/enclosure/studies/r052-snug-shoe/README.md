# Full-width hinge ears and snug cold shoe

This saddle checkpoint derives from r051-wide-end-bands after a printed ear broke during attachment. Print saddle-arm.stl and swing-jaw.stl together from generated/enclosure/r052-snug-shoe. Each ear uses its full 20 mm axial width from the saddle to the pivot. The jaw has clearance for the new ears.

The physical plate measures 18 × 18 × 0.9 mm. The fit calculation assumes 1 mm corner radii. The 1.2 mm channel has an 18.58 mm mouth and a 17.80 mm rear. Both outer bearing lands share a plane. Remove the M2.5 × 25 mm crossbolt, seat the plate by hand and reinstall the crossbolt through the 2.70 mm bore into its captured nut. The wedge takes up lateral play. The crossbolt limits withdrawal. Check plate rocking and removal force on the printed part.

Run build.FCMacro in FreeCAD, then verify_mesh.py and plot_fit.py in the repository CAD Python environment. The build checks nut insertion, plate seating, screw clearances and jaw motion in 5° steps to 105°. The load comparison uses closing.json, the R051 and R052 after.step exports and solid_load_case.py at 2 mm, with R052 repeated at 1.6 mm. Use plot_hinge.py on the resulting test-r051 and test-r052 directories. This fixture models a 50 N static load on the pivot bores. Printed layer adhesion, tightening torque, camera vibration and receiver friction require bench checks.
