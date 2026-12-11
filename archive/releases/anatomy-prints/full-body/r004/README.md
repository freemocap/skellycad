# Four-color full-body trial prints R004

[Topo di Strada mouse](mouse-four-material-U1.3mf) · [Street rat](rat-four-material-U1.3mf) · [Material preview](four-material-preview.png)

Open each 3MF as a project. Keep the parts together, scale at 100%, and retain the saved orientation of the rat. The rat fits the 270 mm U1 bed diagonally with a brim disabled. The projects use the repository's Snapmaker U1 0.4 mm nozzle PLA profile with supports enabled.

| Tool | PLA | Geometry |
| --- | --- | --- |
| 1 | Gray | Body, head skin and tail |
| 2 | Red | Base plate, including its embedded taper |
| 3 | White | Paired eye exteriors around the pupils |
| 4 | Black | Paired pupils along the existing corneal axes |

The mouse uses the R002 adult body and the rat uses the R003 raised base plate. The fixed mm-scale anatomy provides the shape and placement of the eye exteriors. Each print uses a convex exterior around each checkpoint globe and a cylindrical black inlay ending flush with the corneal surface. The pupil diameters of 1.1 mm (mouse) and 2.0 mm (rat) are display choices. The skin and eye volumes have matching boundaries. The interior of the body carries the infill specified by the slicer. The separate skull reference is omitted from the print.

Both 3MF archives declare millimeters. Their layouts use rigid rotation and translation. Their four parts form one connected animal when united. Pairwise overlap volume was below 0.00001 cubic millimeters. The exported parts were read back to check geometry and visible colors. On each eye, the central outward-facing view showed black and two adjacent rays showed white.

| U1 slice | Mouse | Rat |
| --- | ---: | ---: |
| Nose tip to tail root, mm | 86.1 | 231.1 |
| On-bed XY envelope, mm | 37.4 × 100.8 | 266.9 × 266.9 |
| Printed height from model, mm | 37.6 | 75.2 |
| Estimated PLA including supports, g | 14.5 | 156.9 |
| Estimated time | 1 h 05 min | 8 h 04 min |

Snapmaker Orca 2.4.1 produced toolpaths for all four colors on each plate. The rat slice used the saved orientation with automatic orientation and arrangement disabled. The slicer logged an exclusion-triangle diagnostic on both successful slices. The inherited profile lists an empty bed exclusion. Extrusion path endpoints were verified against the rectangular bed bounds. Supports, adhesion and color transitions still need a physical trial.

[Mouse geometry](mouse-validation.json) · [Rat geometry](rat-validation.json) · [Mouse slicing](mouse-slice.json) · [Rat slicing](rat-slice.json)
