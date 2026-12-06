# R008: side-midpoint camera comparison

R008 moves the four side cameras from the R007 corner locations to the centers
of the four sides. This experiment retains the full 1920 by 1200 sensor,
5.76 by 3.60 mm active area and nominal 2.8 mm focal length
[@ifwaterAr0234R007; @econ24CugR02]. It uses the same ideal pinhole projection
and clipping implementation as R007 [@opencvCalibR02; @edmundFovR02].

The optical centers are (250,45), (455,250), (250,455), (45,250) mm relative
to the floor origin, retaining the 45 mm inward offset. Side heights remain
250–300 mm; the top center remains (250,250,450) mm and points down. All five
cameras retain a 5% margin at each image edge and 70–1000 mm clipping bounds.
Clipping bounds do not establish focus limits.

The search is copied from R007: 1,872 symmetric candidates, a 32-candidate
shortlist, then local individual-camera adjustment of aim, height, yaw and roll.
The objective is 60% five-view floor coverage plus 40% five-view lower-200-mm
volume coverage. This is a bounded search, not proof of a global optimum.
R008 selects side heights of 300 mm, aim points (250,250,-100) mm and zero roll;
the top roll is zero. The side optical axes tilt about 63 degrees below horizontal.
The below-floor target specifies direction, not the focus distance.

## Comparison

Both floor measurements below use the same 3.125 mm grid. Volume percentages
come from exact CAD frustum partitions, with no occlusion qualification.

| Region and overlap | R007 corners | R008 midpoints |
| --- | ---: | ---: |
| Floor, at least four cameras | 93.15% | 98.16% |
| Floor, all five cameras | 79.28% | 76.56% |
| Lower 200 mm, at least four cameras | 69.47% | 46.54% |
| Lower 200 mm, all five cameras | 53.27% | 28.33% |

The midpoint layout improves four-view floor coverage but loses about 25
percentage points of five-view lower-volume coverage. The selected overlap
volume is flatter than R007. Top roll is optimized separately in each study;
this compares optimized layouts, not a position-only perturbation.

## Files and review

Source is copied and adapted from `../r007-ar0234-28mm/`. R01 native geometry
is copied only after verifying the hash in `baseline.json`; earlier native
files remain unchanged. R008 is a review study, not an accepted hardware design.

Outputs are under `generated/enclosure/r008-ar0234-midpoints/`:

- `ar0234-midpoints-r008.FCStd`: saved native model showing five-view overlap.
- `selected-layout.json`: poses, optical inputs and search results.
- `comparison.json`: paired floor, height-slice and exact volume results.
- `cad-validation.json`: native hash, shape checks and conservation evidence.
- `five-view.png`, `frustums.png`, `layout.png`: saved review images.

Four simple crossbars in `MountConcepts` reserve space for midpoint mounting.
They are not detailed extrusion profiles or validated joints. Camera housings
are generic envelopes. Coverage excludes frame, mount, animal and tether
occlusion, lens distortion, focus, synchronization and triangulation quality.

In FreeCAD, `ClippedViews` contains the five colored fields; `OverlapSummary`
contains at least two, three, four and five views. Hide one summary before
showing another. `open.FCMacro` opens the saved review and preserves the user's
corner comparison and unrelated work.

## Rebuild and checks

From the repository root, run `optimize.py` with
`tools/cad/.venv/Scripts/python.exe -B`. Following `docs/development.md`, run
`build_cad.py` in a separate pinned FreeCAD Python process with an isolated
`FREECAD_USER_HOME`. Require `cad-validation.json` status `pass` before running
`compare.py` with the CAD tools Python. The comparison requires both R007 and
R008 generated results. Do not rebuild a file with unsaved desktop edits.

Validation passed: 274 valid convex cells, partition volume error below
0.000001 mm3, 600 independent projection/CAD classifications, no generic
camera-body collisions with the original frame, ZIP integrity and reopened
shape validity. Crossbar interfaces are reservations, not validated physical fit.
