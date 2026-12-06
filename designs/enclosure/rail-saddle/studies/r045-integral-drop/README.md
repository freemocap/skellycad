# Integral 100 mm arm and 50 mm drop

R045 replaces the intermediate cold shoe in R044 with a continuous post and a curved gusset. The final tapered socket and its front-loading M2.5 cross-bolt stay at the camera end. The saddle plate spans 100 mm along the rail and the two 10 mm contact bands are 80 mm apart. Print the saddle arm and matching swing jaw from the same revision. Reuse the two M2.5 pivots, two latch screws, camera stop screw, and their matching nuts.

## Build and check

Run build.FCMacro using the existing-session procedure in docs/development.md. Outputs are in generated/enclosure/r045-integral-drop. Use the tools/cad virtual environment to run verify_mesh.py and check both print meshes. Run loads.py for six static load cases on the complete arm, then plot_stress.py for the common-scale surface stress plots.

The fixture holds the top rail pads rigid and distributes force or torque across the two lower shoe lips. The model assumes an isotropic elastic modulus of 2000 MPa and Poisson ratio of 0.35. The forces of 5 N act separately along each design axis. Each torque case applies 50 N·mm about a single axis. Sliding at the rail, camera shoe play, print layer failure, and fatigue require physical tests.

For further revisions recover the source geometry from build.FCMacro, especially the contact bands, drop translation, post, gusset and final sight bore. The jaw and upper clamp now have a wider fastener pattern than R044.

The final meshes each contain one watertight solid. The jaw cleared the rail and upper body in 5° increments from 0° through 105°. At 3 mm nominal mesh size, 5 N downward at the lower shoe produced 0.492 mm of vertical deflection. Combining the three force solutions gives 0.746 mm maximum mean shoe translation for any 5 N direction. Physical break load, grip and lens motion remain unmeasured.
