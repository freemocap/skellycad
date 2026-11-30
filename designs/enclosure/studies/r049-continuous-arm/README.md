# Continuous ribbed arm

R049 derives from R048. The span, elbow, descending ribs and flared receiver share one spline surface construction. The 100 mm saddle, swing jaw and latch hardware use the R048 geometry. The shoe remains 100 mm out and 50 mm down. Print saddle-arm.stl and reuse the R048 jaw.

In build.FCMacro, stations set the two silhouettes, width and transverse rib shape through the bend. The lower end develops parallel walls before the tapered shoe track, retaining nut slot and stop bore are cut. The source checks the modeled foot, nut insertion, sight bore, closed assembly and jaw travel. Run verify_mesh.py on the matching exports.

For comparison run loads.py and plot_stress.py in the CAD virtual environment, then compare.py against the R048 case directories. At a 3 mm nominal mesh size the 5 N vertical case gives 0.422 mm vertical travel. Across all directions, 5 N gives 0.679 mm maximum mean shoe translation. A 50 N·mm moment gives 0.088 degrees maximum fitted tilt. The calculation fixes the rail pads and assumes a homogeneous 2000 MPa material; print breaking strength and rail slip need physical testing.
