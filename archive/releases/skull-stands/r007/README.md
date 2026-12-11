# R007 side-print stems with upward nut access

Print one matching base and stem in millimeters at 100% scale. The stem STLs are already rotated 90 degrees about the assembly X axis and grounded at Z=0: assembly +Y points upward. Keep this orientation in the slicer. The long stem profile lies in the bed plane and the nut-loading slot opens upward. Bases and nickel caps retain their flat-bottom print orientation.

The stem screw passage retains a 3 mm circular clearance envelope with an added 45-degree teardrop crown facing print-up. This avoids a circular roof at the top of the horizontal passage. The nut channel is open upward rather than covered by a bridging roof in this orientation. The irregular cradle and curved underside can still require local supports; inspect those regions and bed adhesion in the slicer. Do not place support inside the upward nut channel. Slicing and physical print quality have not been verified. In-plane filament paths are the orientation objective; measured strength is not established.

Use one M2.5 x 12 mm socket-head cap screw and one M2.5 DIN 934 nut, 5 mm across flats and 2 mm thick, per stand. [@westfieldM25Nut; @westfieldSocketCapDimensions] Insert the nut from the side (+Y in the assembled stand), seat the stem on the locating key, then insert the screw vertically from underneath the base. No washer is included. Tighten gently. Nut position remains low, 3.5 mm above the mouse base or 2.5 mm above the rat base. The screw axis remains X=-8 mm, Y=0; nominal engagement is 2 mm with 1.5 mm beyond the nut.

Print mouse-base.stl with mouse-stem.stl, or rat-base.stl with rat-stem.stl. The common nickel-pocket-cap.stl is unchanged: print two for mouse or four for rat, with two nickels per pocket and glue-in cap retention. R006 pocket positions and capacity remain unchanged.

## Verification and models

Print meshes reopen connected, watertight and consistently wound. Hardware, coin stacks and caps clear the assembly. Sampled nut insertion and stem removal paths clear. The front surface above the joint is preserved and cradle contact checks match prior revisions. Native assemblies retain assembled coordinates for inspection; print STLs have the side-down transform. Native files are saved, ZIP-checked, reopened and closed. Physical fit and joint strength remain untested; the R003 clamped-stem analysis does not validate this screw joint or print orientation.

[Actual geometry and print orientation](../../../generated/skull-stands/r007/joint-preview.png) | [Mouse native assembly](../../../generated/skull-stands/r007/mouse-skull-stand.FCStd) | [Rat native assembly](../../../generated/skull-stands/r007/rat-skull-stand.FCStd)

Current source: designs/skull-stands/src. R006 source preserved in history/r006 and all prior outputs retained. R007 follows the explicit user correction to use side access for printing the stem on its side, superseding the prior rear-only opening preference.
