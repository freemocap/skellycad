# R059 wraparound crossbar T-joint

R059 replaces one R058 flat T-plate at each end of the R010 overhead crossbar. Print two identical brackets. Slide each bracket onto its joint from outside the perimeter rail, with the stem over the crossbar and the lower lip under the perimeter. Use the three R058 M5/T-nut positions per joint. Preload end-inserted nuts if the rail ends will be closed.

The top deck is 8 mm thick, the stem is 24 mm wide, and the lower lip is 5.5 mm thick. The 20.4 mm throat allows 0.4 mm nominal clearance under the 20 mm rail. The fastener seats leave 2.5 mm of printed material. Both installed positions and their horizontal insertion paths cleared the two nominal rail profiles in CAD. Check the printed throat, screw engagement and seating on the actual extrusion.

## Reproduce the study

Run build.FCMacro through the existing FreeCAD session as described in docs/development.md. It reads the R010 frame and R058 baseline and creates the native models, STL and two STEP solids in generated/enclosure/r059-wraparound-top-t. Run tools/cad/solid_load_case.py separately on before.step and after.step using lift.json, at mesh sizes 3 mm and 2 mm. Name the result directories before-3mm, before-2mm, after-3mm and after-2mm. Run the same solver on after.step with lip-bearing.json at 2 mm into lip-2mm. Run render_lift.py with the tools/cad Python environment to generate the comparison figure.

## Lifting assumptions

The lift case applies 25 N upward to two patches under the crossbar stem and fixes the two perimeter screw seats. With 3 mm then 2 mm meshes the baseline mean displacement was 0.473 and 0.464 mm. R059 gave 0.111 and 0.115 mm. A separate idealized fixture on the two lower-lip bearing lands gave 0.489 mm at 2 mm mesh. These are separate fixture cases. Actual load sharing depends on clearance, screw preload and contact. The isotropic linear material has E = 2000 MPa and Poisson ratio 0.35. The study excludes layer failure, T-nut pullout, impact, off-center carrying and the other cube joints.

Bench-test the complete empty frame with representative ballast at its intended carrying mass before using the bar as a handle. Check for cracks, joint movement and permanent set after unloading. This prototype has no established working load.
