# Adjustable midrail corner, R052

Four identical printed corners connect a movable rectangular layer to the R011 20-2020 frame. Each bracket wraps the two outside faces of one upright. Short shelves locate the horizontal rails vertically. The arms sit alongside the members so the 500 mm stock fits the nominal 500 mm distance between post faces.

## Hardware and assembly

For the ring, use four prints, four 500 mm rails and 24 sets of 75-3581 M5 × 8 button-head screws and slide-in T-nuts. The STL is in millimeters with its flat base on the build plane.

1. Print one corner and test it against one post and two rail offcuts or ends. Check that the button heads seat and the T-nuts tighten before the screws bottom out. The 3 mm printed seat leaves 5 mm of nominal screw projection.
2. Load one nut in each of the two outside upright slots. Slide-in nuts need access from the rail end. On a closed cube this can require opening the top corners. Load four nuts per horizontal rail, two near each end, in the outward-facing slot.
3. Set the brackets at the same height, then rest the four horizontal rails on the ledges. Fit two screws per horizontal rail end and one into each adjacent upright face. The post screw heights are staggered. The four corner brackets use successive quarter turns about the vertical axis.
4. Support the ring when changing height. Loosen the eight post screws, move the corners evenly, level the rails and retighten. The nominal model has zero end clearance. Measure the smallest post spacing across the intended travel before assembly. If a rail binds, check the frame for squareness and allow end clearance on that rail.

## Checkpoint and reproduction

The source is build.py, run with build.FCMacro in the existing FreeCAD session as described in docs/development.md. HEIGHT is the horizontal rail center elevation from the bottom of the R011 frame, initially 270 mm. The baseline is generated/enclosure/r011-recessed-corner-cube/clear500-cube-frame-r011.FCStd. Outputs are under generated/enclosure/r052-sliding-midrail-corner.

The build verified one valid solid, a closed STL mesh and zero positive-volume interference between each bracket and the four middle rails and original frame at mid-height. Solid volume is 25.51 cubic centimeters per corner. The bolt and nut fit, sliding friction and load capacity require a physical trial.
