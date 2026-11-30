# R013 rounded shoe hanger

Rounded revision of [R012](../r012-short-shoe-hanger/README.md), preserving its
30 mm drop, shoe channel, 44 mm bolt spacing and hardware requirements.
R012 remains unchanged. This is a new fit prototype, not a physically verified part.

The top plate is 3.5 mm thick instead of 5 mm (30% thinner), with 7 mm plan-view
corner radii and 0.6 mm edge rounds. The stem has 4 mm corner radii and 2 mm
blends into both plates. The receiver has 2.5 mm outside corner radii and 0.7 mm
edge rounds. Functional shoe surfaces retain the R012 dimensions.
Counterbores are now 1 mm deep, preserving 2.5 mm screw seats and the nominal
M5 engagement. Screw heads protrude farther beneath the thinner plate.

Use R012 assembly instructions and hardware: two M5 x 8 screws with slide-in
T-nuts, an M3 x 35 retaining bolt with locking nut, and the metal shoe adapter.
Check actual fit and stiffness before loading. Inspect slicer supports carefully:
rounded edges reduce bed contact in the supplied side-down orientation; add a brim
and supports as needed. Do not allow support scars to obstruct the shoe channel.

- [Builder](build.py)
- [Open saved review](open.FCMacro)
- [Print STL](../../../../generated/enclosure/r013-rounded-shoe-hanger/short-shoe-hanger-r013.stl)
- [FreeCAD](../../../../generated/enclosure/r013-rounded-shoe-hanger/short-shoe-hanger-r013.FCStd)
- [Validation](../../../../generated/enclosure/r013-rounded-shoe-hanger/validation.json)

Valid single solid; nominal adapter insertion and retention checks, screw/tool
clearance, native ZIP/reopen and STEP roundtrip all pass. Independent STL checks
confirm one watertight body, consistent winding and positive volume. Saved R013
is open for review. The previous desktop R012 was saved separately as
`generated/enclosure/r013-rounded-shoe-hanger/r012-desktop-preserved.FCStd`
before its tab was closed; unrelated documents were preserved.
