# R017 twin-arm hanger

Replaces the R016 central stem and tabs with two separate rounded arms. The
part remains one printable solid: the arms share the top plate and shoe body.
Each arm is 4 mm wide and 12 mm deep, with 1.8 mm longitudinal corner radii
and 1.5 mm blends at all four plate junctions. The straight inner gap is 18 mm;
root blends narrow the opening near the ends. A 16 x 10 mm rectangular housing
envelope passes completely front-to-back through the middle of the opening.
This envelope is a chosen fit target, not a universal USB connector dimension.
Check your connector housing before printing; oversized overmolds may not fit.

The plate remains 3.5 mm thick and drop remains 30 mm. The shoe body is widened
from 27 to 33 mm to support the arm roots; its external corner radius increases
to 3.5 mm. The shoe channel and mounting holes remain unchanged. Use an
**M3 x 40 retaining cross-bolt**, replacing the earlier M3 x 35, with a locking
nut. The two M5 x 8 rail screws and slide-in T-nuts remain the same.
Functional hole and shoe edges retain their clearances; outer plate and receiver
edges are rounded. No cable retaining nubs, tabs or projecting hooks remain.

- [Builder](build.py)
- [Open saved review](open.FCMacro)
- [Print STL](../../../../generated/enclosure/r017-twin-arm-hanger/short-shoe-hanger-r017.stl)
- [FreeCAD](../../../../generated/enclosure/r017-twin-arm-hanger/short-shoe-hanger-r017.FCStd)

Use R013 assembly guidance with the longer retaining bolt. Inspect support
placement and bed contact in the slicer before printing; remove supports from
shoe and screw recesses. Geometry checks pass for the plug passage, shoe
insertion/retention and M5 screw/tool access. Native ZIP/reopen and STEP roundtrip
pass; independent STL checks confirm one watertight body with consistent winding.
Actual hardware fit and strength are unverified. R017 is saved and open for
review. R016 desktop state was separately saved before closing its tab; earlier
source and native revisions remain unchanged.
