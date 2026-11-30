# Curled rat tail R005

[Four-material U1 project](../../../../releases/eye-tracker/full-body/r005/rat-four-material-U1.3mf) · [Full native anatomy model](../../../../generated/eye-tracker/body-registration/r005/rat-curled-tail.FCStd) · [Profile and top views](../../../../releases/eye-tracker/full-body/r005/curled-tail-preview.png)

The distal tail bends through 230.35 degrees around a 34 mm centerline radius, starting at local sculpt Y = 155 mm. The bend preserves centerline arc length by construction. Tail cross-sections rotate with the tangent. The lower 428,086 gray-part vertices are unchanged. All source coordinates and material assignments derive from the R004 four-material rat. The new pose is a display and print-layout choice.

The curled tail has zero Boolean overlap with the fixed torso. All four material solids pass manifold conversion and pairwise volume-intersection checks. Their union has one component above 0.001 cubic millimeters; other Boolean artifacts have absolute volume below 0.000000000001 cubic millimeters. The body is closed. Native archive integrity, reopening, the seven expected objects and the base plate solid were checked. The new FreeCAD document was saved and closed.

The 100% scale project declares millimeters. A rigid in-plane rotation places it in a 208.81 by 208.71 mm footprint on the U1 bed. Height is 75.23 mm. Print scale and nose-to-tail-root body length retain the R004 definitions.

Run build.py with the CAD tooling Python, native.py with the pinned FreeCAD Python, and preview.py with the CAD tooling Python from the repository root. The scripts preserve R004 and write R005 outputs.
