# R062 rounded six-bolt corner cap

The cap wraps the two exterior faces of each of the three perpendicular 20 mm rails at an R011 cube corner. Each rail receives two M5 screws and T-nuts, six total per cap. Screws are staggered at 36 and 48 mm from the corner datum. Shell thickness is 5.5 mm with 2.5 mm counterbore seats, sized around the existing M5 x 8 hardware. The arm ends and shoulders have 3 mm rounds and the outer edges have 1 mm rounds.

The cap approaches from outside along the corner diagonal. End-loaded T-nuts must be inserted before blocking the rail ends. For an assembled frame, use preloaded nuts or compatible drop-in nuts. Fit two outside slots per rail. One cap can rotate to any of the eight cube corners because the three equal arms can be permuted. Eight caps require 48 screw and nut sets.

The STL is in millimeters with one outer face at Z=0. The two remaining faces rise from the bed and the horizontal arms form bridges. Inspect slicer supports under the raised arms before printing. The 5.5 mm shell projects beyond the original rail envelope and becomes the support surface at lower corners.

## Verification and lineage

Read build.py and run build.FCMacro through the existing FreeCAD IPC described in docs/development.md. Outputs are under generated/enclosure/r062-six-bolt-corner-cap. The source reads the R011 frame without modifying it. The build checks one valid solid, a closed STL, native archive integrity, two screw locations per rail, shaft/head clearance within the cap, seated rail clearance and nine sampled diagonal installation positions.

Physical nut engagement, fit, clamp force and load capacity remain unverified. Print one cap for a fit trial before a batch. This revision is the current corner-cap design, separate from the R057 midrail corner and R060 top T wrap.
