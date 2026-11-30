# Four-model U1 project with the forward rat baseplate

Open Mouse-and-rat-four-models-U1.3mf as a project. The rat skull baseplate is at the saved R39/R43 position: 9 mm toward the nose and 0.720134 mm down from the EB02 position. Units remain millimeters at 100% scale. Full mouse, full rat, mouse skull assembly and rat skull assembly are included.

Filament mapping is unchanged: 1 red baseplates, 2 black pupils/corneas, 3 white bodies/skulls/outer beam, 4 yellow sclera and continuous core. Snapmaker PLA SnapSpeed @U1 profiles and prior settings are retained, including 100% rectilinear infill for the rat skull assembly.

The source is the complete matched, filled RAT-R32-EB02 print assembly used in R018. No skull reconstruction, smoothing or remeshing was performed. To close the old seat, only the overlap between the old plate and the preserved pre-cut EB02 filled skull is restored. This input was recovered through the repository archive restoration workflow, hash-verified as 12429e5d683ceba5eb8550ccb70c1abd8108ef05a1da103d1604c326fcb15e6d, and retained in sources/. The new plate volume is then subtracted from the white skull material.

Geometry checks show approximately 35.333 mm3 restored at the old seat, no change outside the two plate regions within numerical tolerance, and no volume change within the original 3.375 mm beam envelope. Yellow sclera/2.4 mm continuous core and black pupils remain byte-identical; the yellow component is one connected watertight volume. The other three models, plate faces, material mapping, scale and layout are retained. The four rat material meshes are watertight. Inter-material overlaps remain below the original EB02 0.01 mm3 seam tolerance.

validation.json records exact source hashes and checks. saved-project-check.json records actual saved mesh readback. slice-validation.json records the completed U1 slice when present. Physical printing remains untested. R019 was only a position review; this revision includes the local material-interface update.

![Updated four-model geometry](project-preview.png)

Source attribution: Rat skull + mandible, scienceminer, Thingiverse 469391, Creative Commons Attribution Share Alike as supplied; retain LICENSE-source.txt.

Snapmaker Orca completed the exact saved layout with exit 0: 414 layers, estimated 9 h 11 min 42 s, 163.65 g total. Four objects, four tools and extrusion endpoint bed bounds passed. The slicer emitted the recorded exclude-triangle diagnostics; physical print success remains untested.
