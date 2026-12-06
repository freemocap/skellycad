# R014 cable hook hanger

Adds an integral cable hook on the back (+Y, opposite shoe entry) of the
[R013 rounded hanger](../r013-rounded-shoe-hanger/README.md). All mounting,
shoe and drop dimensions remain unchanged. Earlier revisions are preserved.

The hook is 6 mm tall along the stem, with 3.5 mm nominal walls, rounded
edges and a 5 mm side opening between the return tip and stem. A nominal
4 mm diameter vertical cord can enter from the +X side without threading its
connector through. This is a loose cable guide, not a snap latch or qualified
strain relief. Actual cord diameter and print fit remain unmeasured.

Use R013 hardware and assembly instructions. Inspect slicer supports around
the hook and clean the cable path before use. Do not force an oversized cord.

- [Builder](build.py)
- [Open FreeCAD review](open.FCMacro)
- [Print STL](../../../../generated/enclosure/r014-cable-hook-hanger/short-shoe-hanger-r014.stl)
- [FreeCAD model](../../../../generated/enclosure/r014-cable-hook-hanger/short-shoe-hanger-r014.FCStd)

Checks passed: single valid solid; sampled 4 mm cord insertion corridor;
existing adapter insertion/retention and screw/tool clearance; native save,
ZIP integrity and reopen; STEP roundtrip; watertight single-body STL with
consistent winding and positive volume. Physical fit and strength remain
unverified. Saved R014 is the current desktop review. Previous R013 desktop
state was preserved in the R014 output folder before its tab was closed.
