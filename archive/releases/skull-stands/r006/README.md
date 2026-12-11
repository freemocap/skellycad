# R006 rear-access nut, vertical screw

Print one matching base and stem in millimeters at 100% scale. Each STL is grounded at Z=0. Use one M2.5 x 12 mm socket-head cap screw and one standard M2.5 DIN 934 nut (5 mm across flats, 2 mm thick) per stand. Screw dimensions follow the existing supplier table. [@westfieldM25Nut; @westfieldSocketCapDimensions]

The nut bottom is Z11.5 mm: 3.5 mm above the mouse base and 2.5 mm above the rat base. The screw is vertical, with its head recessed 0.5 mm above the table plane. Its nominal thread engagement is 2 mm, with 1.5 mm beyond the nut. The front locating key is 6 x 4 x 1.5 mm with 0.20 mm socket allowance per side and at the top. Broad flares, cradle, skull height and rat nickel pockets remain unchanged; mouse pockets now sit at X=0, Y=+/-13 mm, with unchanged four-coin capacity.

## Printing and assembly

Print the base flat-side down and stem on its flared foot. The joint has vertical screw bores and a horizontal rear-loading nut slot, 5.3 mm wide and 2.3 mm tall. Its roof bridges the short 5.3 mm width. Inspect the slicer preview for this bridge and the recessed screw-head transition; avoid trapped support inside these passages. The upper curved stem and fitted cradle still require their own support review. No slicer or physical print trial has been performed, so clean printing is a design objective rather than a verified result.

Slide the nut into the low rear slot, align its hole and seat the stem over the front key. Insert the 12 mm screw vertically from underneath and tighten gently. No washer is included. The slot prevents nut rotation; hold the nut during initial assembly until the screw engages. It remains removable through the rear slot when unfastened.

Print two nickel caps for mouse or four for rat. Load two nickels in each pocket, then glue the clearance-fit caps into their seats. Keep glue out of the screw hole. Remove the skull before loosening the stand.

## Files and checks

- Mouse: mouse-base.stl and mouse-stem.stl.
- Rat: rat-base.stl and rat-stem.stl.
- Shared: nickel-pocket-cap.stl.

Separate print parts are connected, watertight and consistently wound after export/reload. Hardware, caps and modeled nickel stacks clear. Sampled stem extraction and nut insertion clear. Cradle proximity checks are unchanged. Native assemblies are saved, ZIP-checked, reopened and closed. Joint strength and print fit remain untested; prior R003 clamped-stem analysis does not establish screw-joint strength.

[Actual model views](../../../generated/skull-stands/r006/joint-preview.png) | [Mouse native assembly](../../../generated/skull-stands/r006/mouse-skull-stand.FCStd) | [Rat native assembly](../../../generated/skull-stands/r006/rat-skull-stand.FCStd)

R006 replaces the rejected visible R005 nut access. The screw and nut axis are at X=-8 mm, Y=0. The slot opens only toward the rear (-X), opposite the muzzle (+X). The front surface above the joint is checked against the original stem, and a ray check verifies open access from the rear. Source: designs/skull-stands/src. R005 source and outputs remain preserved; R006 derives the unchanged surfaces from R003 meshes. Reference hardware models show envelopes rather than helical threads.
