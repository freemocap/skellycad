# Wide hinged saddle and cantilever load case

R028 derives from R027. The 80 mm saddle places the two contact bands 60 mm apart. The cold shoe sits 100 mm from the rail face. Use five M2.5 × 25 mm screws and five nominal 5 mm across-flats × 2 mm thick nuts. Feed the hinge nuts from the rear, the latch nuts from the outer jaw ends, and the shoe-stop nut from above. The screw passes through each nut between two printed retaining faces. Tighten the latches from above.

## Reproduce the comparison

Run build.FCMacro using the FreeCAD workflow in docs/development.md. It exports the assembly, both STLs and three STEP solids under generated/enclosure/r028-wide-saddle. Run verify_mesh.py with the tools/cad virtual environment. For analysis, run the following PowerShell commands from the repository root.

~~~powershell
$d = 'generated/enclosure/r028-wide-saddle'
$case = 'designs/enclosure/studies/r028-wide-saddle/gravity.json'
$bin = '.cad-tools/FreeCAD_1.1.4-Windows-x86_64-py311/bin'
foreach ($variant in 'before','trial','after') {
    & tools/cad/.venv/Scripts/python.exe tools/cad/solid_load_case.py "$d/$variant.step" $case $bin "$d/$variant-3mm" --size 3
}
& tools/cad/.venv/Scripts/python.exe designs/enclosure/studies/r028-wide-saddle/render_comparison.py
foreach ($variant in 'before','after') {
    & tools/cad/.venv/Scripts/python.exe tools/cad/solid_load_case.py "$d/$variant.step" $case $bin "$d/$variant-2mm" --size 2
}
~~~

The reusable tool accepts one STEP solid in millimeters. Each selection box contains xmin, ymin, zmin, xmax, ymax, zmax in world coordinates. Edit the fixture boxes, loading boxes, signed Z force, elastic modulus and Poisson ratio for the new part. Use a separate output directory for each case. Inspect arm.inp to confirm node selections. Open arm.frd in a CalculiX-compatible results viewer for displacement, strain and strain-energy density. result.json reports the mean vertical displacement of the loaded nodes and checks that the vertical support reaction balances the applied load.

## Using the fields to revise a print

Keep the fixture, applied force and material model consistent across variants. Check that
the selected nodes lie on the intended bearing and loading faces. Gmsh meshes each STEP
solid with quadratic tetrahedra. CalculiX solves the linear elastic case and writes the
strain tensor and strain-energy density to arm.frd. Inspect low-energy regions as candidates
for relief. Preserve material that carries other expected loads or defines a fit, screw
seat or bearing face. Re-solve the edited geometry because cutting an opening changes
the load path. Compare the solid volume and the mean displacement at the loaded nodes.

The saddle renderer reads the three 3 mm case directories above. It projects the surface
mesh from matching viewpoints and colors it by EYY, the normal strain along this arm.
It writes strain-comparison.png and strain-turntable.gif in the generated study directory.
All panels clip the color scale at �400 microstrain. For a differently oriented part,
choose the appropriate strain component and label the axes and scale accordingly.
Use the finer-mesh comparison to check how sensitive the displacement is to mesh size.

## Results and scope

The modeled arm carries 5 N distributed equally among selected nodes on the two shoe lips. The two upper rail-bearing bands are fixed in all directions. The material is homogeneous and isotropic with an assumed modulus of 2000 MPa and Poisson ratio of 0.35. This fixture excludes jaw compliance, bolt preload, rail slip, layer adhesion and creep.

At 2 mm nominal mesh size the unrelieved wide arm deflected 0.455 mm and the final arm deflected 0.512 mm. At 3 mm the first relief pattern deflected 0.629 mm and the final arm deflected 0.499 mm. The first pattern cut into the front deck and arm flange. The baseline field showed lower strain-energy density toward the rear deck, so the final design preserves the front deck and flange. The jaw opening was chosen geometrically and needs a physical clamp test. The two final parts occupy 73.33 cm³, saving 9.47 cm³ against the unrelieved wide design. Validate a print with the intended load, fastening torque and print orientation before relying on its grip.
