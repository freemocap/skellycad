# R015 recessed cable channel

Replaces the projecting R014 hook with a recess in the back of the rounded
R013 stem. All shoe, rail mounting and drop dimensions remain unchanged.
Earlier models remain available. This is a fit prototype.

The pocket is 6 mm wide, 5.5 mm deep and 18 mm long, with 1.2 mm internal
rounds. Two opposed pairs of rounded nubs leave a 3.8 mm throat. A nominal
4 mm cable clears the seated pocket; pressing it past the nubs requires
jacket deformation. Grip, insertion force and compatibility are unverified.
The rounded pocket ends let the cable bend out toward the camera and rail;
there is no cable passage through the top mounting plate.

The central remaining spine is 10.5 mm deep. Removing material saves about
560 mm3 relative to the plain rounded hanger, but does not inherently improve
strength. No structural or load test has been performed. This is a cable guide,
not qualified strain relief. Do not force a stiff or oversized cable through
its throat; the dimensions can be revised after the first fit test.

Use [R013 assembly and hardware notes](../r013-rounded-shoe-hanger/README.md).
Inspect slicer supports and clean the pocket before inserting the cable.

- [Builder](build.py)
- [Open saved FreeCAD review](open.FCMacro)
- [Print STL](../../../../generated/enclosure/r015-recessed-cable-channel/short-shoe-hanger-r015.stl)
- [FreeCAD model](../../../../generated/enclosure/r015-recessed-cable-channel/short-shoe-hanger-r015.FCStd)

Validation passed: valid single solid, 4 mm seated cable clearance, adapter
insertion and retention, M5 tool/bolt access, native ZIP/reopen, STEP volume
roundtrip, and independent watertight single-body STL with consistent winding.
These checks do not establish snap-in performance. The initial spherical nub
construction failed STEP volume equivalence; rounded cylindrical nubs resolve
that discrepancy in the delivered model. Saved R015 is open in FreeCAD; the
previous R014 desktop was saved separately before closing its tab.
