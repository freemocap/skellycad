# R007: five AR0234 cameras at 2.8 mm

This review study uses the full rectangular 1920 by 1200 image for all five
cameras. The requested IFWATER variant lists an AR0234 sensor and 2.8–12 mm
manual zoom lens [@ifwaterAr0234R007]. The modeled 5.76 by 3.60 mm active area
is derived from 1920 by 1200 pixels at 3 micrometers [@econ24CugR02].
All lenses stay at a nominal 2.8 mm. Ideal pinhole projection follows the R04
implementation [@opencvCalibR02; @edmundFovR02].

The preserved R01 frame provides a 500 mm clear cube. `baseline.json` pins its
native file hash against the October 31 migration inventory. Geometry and
polygon clipping were copied from historical R04; the new builder is adapted
for current paths. Historical builders and accepted checkpoints remain unchanged.
This is a study, not a selected hardware configuration.

## Search and interpretation

`optimize.py` searches 1,872 symmetric poses over corner height 250–300 mm,
aim height -150–150 mm, roll 0–165 degrees, and top roll 0–45 degrees. It
refines 32 candidates at 12.5 mm spacing and performs individual-camera local
adjustments to height, aim, yaw and roll. The objective weights five-view floor
coverage 60 percent and lower-200-mm volume coverage 40 percent. Final samples
use 6.25 mm spacing. This bounded search does not establish a global optimum.

Corner optical centers remain 45 mm inward from adjacent walls. The top center
remains 450 mm above the floor and points vertically down. Five percent of each
image edge is reserved. Near/far clipping is 70/1000 mm; these distances are
model bounds, not demonstrated focus limits. The cameras use generic housing
and mount envelopes, not measured IFWATER mechanical geometry.

Output is `generated/enclosure/r007-ar0234-28mm/` from the repository root:

- `ar0234-28mm-r007.FCStd`: saved review, initially showing five-view overlap.
- `selected-layout.json`: exact poses, sensor inputs, sampled coverage and search record.
- `cad-validation.json`: exact volume coverage, shape validation, file hash and analytic checks.
- `five-view.png`, `frustums.png`, `layout.png`: review images.

In FreeCAD, toggle `ClippedViews` children for individual colored fields.
`OverlapSummary` includes at least two, three, four and five views. Hide the
five-view solid before showing other summaries. `FullFrustums` includes the
image edge margins; `UsableFrustums` excludes them.

Coverage means ideal geometric visibility. It does not establish focus,
depth of field, distortion calibration, animal/tether occlusion, synchronization
or triangulation accuracy. A rectangular footprint cannot match every edge of
a square floor. Top roll is allowed to trade floor corners for lower-volume
overlap under the combined objective.

## Rebuild

From the repository root, run the optimizer with the CAD tools Python:

```powershell
tools/cad/.venv/Scripts/python.exe -B designs/enclosure/studies/r007-ar0234-28mm/optimize.py
```

Follow `docs/development.md` for a separate build process, with an isolated
`FREECAD_USER_HOME`, and run `build_cad.py` using the pinned FreeCAD Python.
The builder saves, validates, reopens and closes its documents. Success requires
`cad-validation.json` status `pass`. Reuse a matching desktop review document;
do not rebuild its file while it has unsaved edits.
