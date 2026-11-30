# Full-body registration review R001

Use Topo di Strada as the mouse head starting surface and Street rat as the rat starting surface. Both require local edits. Keep the species-specific skull, eyes and base plate as the datums when editing the body.

[Mouse FreeCAD review](../../../../generated/eye-tracker/body-registration/r001/mouse-body-review.FCStd) · [Rat FreeCAD review](../../../../generated/eye-tracker/body-registration/r001/rat-body-review.FCStd) · [Six original silhouettes](six-models.png) · [Head overlays](head-fits.png) · [Eye direction comparison](eye-directions.png) · [Source hashes, transforms and measurements](registrations.json)

In the mouse document, hide the visible body before showing another. Each file contains separate skull, sclera, cornea, optical-axis lines and a native copy of the mounted base plate. Colors identify anatomy for review. A print derivative still needs a closed body, eye sockets, separate material volumes and interference checks.

## Fit recipe

The mouse uses the hash-verified R19 monocular checkpoint and its R04 landmark eye definitions. The rat uses the hash-verified R43 binocular review checkpoint and R14 eye definitions. The rat species selector still points to the separately verified R01 monocular assembly. See the [mouse](../../mouse/anatomy/history/r004-landmark-eyes/README.md) and [rat](../../rat/anatomy/history/r014-registered-eyes/README.md) eye records for the underlying placement uncertainty.

The input STLs have no established physical units, age, strain or specimen measurement. The inventory retains the supplied paths and hashes. Redistribution permissions were not established. Topo uses a 42,000-triangle review derivative. The original vertices can be placed using the same recorded transform.

1. Pick the visible center of the sculpted eye relief on each side. Intersect the selected image ray with the outward surface. Regular house mouse uses frontal picks because its faceted eyes are ambiguous in profile. These are candidate surface landmarks.
2. Match the distance and midpoint of the picks to the two checkpoint corneal apices. This gives one uniform scale. Align the bilateral vector, then rotate about it until the projected eye-midpoint-to-nose direction matches the direction to the front of the skull. The bone proxy averages vertices within 0.25 mm of the anterior extent. The proxy sets pitch only. The remaining nose length provides an independent check along that direction.
3. To place the unmodified STL, multiply each source vertex as a homogeneous column by its recorded 4-by-4 matrix. Output coordinates are checkpoint millimeters. All four rotations have determinant +1. The fit fixes eye spacing by construction. Moving each image pick by two pixels probes sensitivity to reading the same feature only.
4. Compare the local relief direction with each reference eye axis. Average outward face normals weighted by triangle area within three radii of the eye pick (mouse 0.4, 0.7 and 1 mm, rat 0.8, 1.4 and 2 mm). A relief surface normal is a proxy for the artist's eye direction. Measure skull coverage with opposing lateral rays on a 34-by-24 anterior/dorsal grid. These checks use the display body meshes, up to 42,000 triangles. Report only rays that intersect both surfaces. This test can miss ventral, anterior and posterior exposure.

| Body | Scale (mm/source unit) | Soft nose ahead of skull proxy (mm) | Largest sampled lateral bone protrusion (mm) | Skull beyond body by >0.1 mm (paired rays) | Approx. nose to tail root (mm) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rybson88 mouse | 6.794 | −1.48 | 1.63 | 119/798 | 45 |
| Regular house mouse | 0.60 | 0.74 | 5.70 | 127/824 | 58 |
| Topo di Strada | 0.675 | 0.02 | 1.10 | 14/900 | 53 |
| Street rat | 2034.8 | 4.56 | 1.06 | 5/870 | 159 |

Body lengths are approximate side-view straight chords from the nose to the visually estimated tail root in the sculpted posture. At 10 weeks, published nose-tip to tail-base lengths were 86.0 ± 0.6 mm in C57BL/6J mice (n=10) and 83.1 ± 0.5 mm in 129S1/SvJ mice (n=7), mean ± SEM. These cohorts and postures differ from the sculpts. The discrepancy warrants a separate torso fit before using a mouse model for whole-animal clearance. Rat torso length still needs an independent check for the intended animal. [@chakraborty2017MouseBodyLength]

The origami mouse and low-poly rat have broad planar faces that make the eye relief difficult to distinguish from adjacent facets. They remain silhouette references. Regular house mouse has especially uncertain eye picks. Topo has the best combined mouse eye direction and lateral coverage in this screen, but the soft nose has almost no anterior allowance. Its muzzle and lower jaw outline need review. Street rat has the closest eye directions and a distinct muzzle allowance.

## Mount and material review

A dorsal ray through the center of the base plate's world bounding box meets the upper plate surface 3.15 mm above Topo and 3.22 mm above Street rat. These describe local exposure in the fitted sculpt. The required plate footprint, screw access, optical visibility and tissue thickness still need review. The ray does not establish seating. The rat and Topo review bodies have open or otherwise non-watertight geometry. The overlapping display meshes require repair and partitioning before multimaterial slicing.

The next anatomy decision is the intended strain, age or measured body length for each species. Review the body and eye picks against a scaled lateral and dorsal reference in that posture, then correct the muzzle, jawline and torso while retaining the existing eye and mounting datums.
