# R021 four-tongue corner prototype

An independent interpretation of the user's three-way bracket screenshot for
80/20 20-2020 rails. Two upright tongues engage adjacent slots of one upright;
two horizontal tongues engage the upper slots of perpendicular horizontal rails.
This is a fit prototype, not an accepted structural connector.

## Dimensions and interface

All dimensions are millimetres. The cap is 20 x 20 x 3. Tongues project 15 beyond
the cap or seating plane. Each has a 4.8-wide neck, 7.0-wide retaining head and
4.5 insertion depth. Cap edges have a 0.65 radius; head edges 0.35; neck edges 0.25.
Four 2.5 pilot bores are intended for tapping M3 x 0.5 after printing.
Use four M3 x 6 set screws as the initial trial hardware; final seating and screw
projection require checking on the actual rail. The purchased M5 x 8 screws do
not fit this part. No helical threads are printed.

The nominal 20 mm profile is documented by 80/20 [@eightyTwentyProfile2020Enclosure].
The user-supplied profile drawing shows a 5.26 slot mouth. Internal rail geometry
here is a deliberately simplified 7.32-wide, 5-deep rectangular cavity behind
a 1.5-deep mouth. These internal dimensions and the resulting fit are provisional,
not a reconstruction of the full curved vendor profile. The manufacturer page
returned HTTP 403 during this review. No dimensions were inferred from the
Amazon product photograph; it supplies layout inspiration only.

The set screw bears on the slot floor and lifts the tongue head against the
slot lips. Printed M3 threads and layer adhesion limit clamping strength; this
has not been load tested. Do not use the cap as a qualified suspension fitting.

## Print and assembly trial

1. Print `slot-fit-coupon-r021.stl` first. Place its broad retaining-head face
   on the bed. Deburr and check that it slides into an open rail end without force.
2. Tap its pilot M3 x 0.5 and test gentle clamping with an M3 x 6 set screw.
   Stop if the thread strips, the tongue cracks, or the screw bottoms without
   holding. Revise the fit before printing multiple connectors.
3. Print the corner with its two upright tongues vertical. Use support beneath
   the cap where it sits above the bed and beneath unsupported retaining lips.
   PETG, 0.2 mm layers and at least four perimeters are trial settings, not a
   demonstrated process specification. Keep support out of the pilot holes.
4. Tap all four holes. Slide the horizontal rails over the horizontal tongues,
   then slide the upright over both vertical tongues. Seat against the cap and
   tighten gently. All four screws remain accessible from the exposed slot faces.

The plate lies between the upright end and the upper faces of the horizontal
rails. Unlike R011's end-to-end corner cube, this topology does not automatically
preserve a 500 mm clear cube with twelve 500 mm rails. A full-frame layout must
account for the 3 mm plates and rail overlap before committing to a cut list.

## Files and verification

Run `build.py` with the pinned FreeCAD Python in an isolated hidden process.
Outputs are under `generated/enclosure/r021-four-tongue-corner/`:

- `four-tongue-corner-r021.FCStd`, `.stl`, `.step`: printable part.
- `slot-fit-coupon-r021.stl`, `.step`: single-tongue fit test.
- `corner-assembly-r021.FCStd`: translucent, short rail envelopes for seating review.
- `validation.json`: solid and simplified rail-clearance checks.

`review.FCMacro` opens the part in the existing desktop session. Native ZIP
integrity, reopened shapes, STEP volume round trips, one-solid topology and mesh
watertightness are checked. Clearance checks apply only to the simplified rail
envelopes; they establish neither actual fit nor stiffness. Previous revisions
and the supplied twist-in asset are unchanged.

