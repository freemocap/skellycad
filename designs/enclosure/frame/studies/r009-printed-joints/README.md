# R009: 500 mm stock frame and printed joint trials

This is the first fabrication trial for the user's 24 purchased 500 mm lengths
of 80/20 20-2020 and 50 M5 by 8 mm slide-in T-nut assemblies, part 75-3581.
The profile family is 20 by 20 mm [@eightyTwentyProfile2020Enclosure]; the bolt
assembly specification is documented by the supplier [@eightyTwentyBolt753581R009].
The supplied cross-section drawing gives a 5.26 mm slot opening. No personal
order or payment details are copied into the source tree.

## Assembly and lineage

The R01 connection arrangement is adapted to thirteen 500 mm members: four
uprights, eight perimeter rails and one overhead crossbar. Outside dimensions
are 540 by 540 by 500 mm; the nominal clear opening is 500 by 500 by 460 mm.
Eighteen identical brackets connect the sixteen perimeter-rail ends and two
crossbar ends. The frame requires 36 bolt/T-nut assemblies before accessories.
Historical sources and saved R007/R008 camera studies remain unchanged.
This builder creates new geometry; it does not execute historical builders or
reuse a native checkpoint. Slot internals are illustrative, not supplier CAD.

The new model contains the basic frame and joints only. Camera mounts, feet,
cable clips, midpoint rails and renewed optical optimization are later stages.
The previous optical results do not directly apply to the reduced height.

## Bracket and trial set

The prototype has 36 mm legs, 18 mm width, 6 mm walls, two 2.5 mm side gussets,
5.5 mm through-holes, and 10 mm diameter screw-head recesses. Hole centers are
24 mm from the inside corner. The provisional bolt seat is 2.5 mm thick.
Locating ribs are 4.95 mm wide and 0.8 mm deep. These are design choices for
testing, not verified printer clearances or structural ratings.

Print one of each of these six files first:

| STL basename | Test |
| --- | --- |
| `bracket-rib4p95-seat2p5` | Complete gusseted bracket |
| `coupon-rib4.8-seat2p5` | Loose rib candidate, 2.5 mm seat |
| `coupon-rib4.95-seat2p5` | Nominal rib candidate, 2.5 mm seat |
| `coupon-rib5.1-seat2p5` | Close rib candidate, 2.5 mm seat |
| `coupon-rib4p95-seat2` | 2 mm seat, nominal rib |
| `coupon-rib4p95-seat3` | 3 mm seat, nominal rib |

Each STL is in millimeters and already rests on a side at Z=0. Keep the filenames
associated with the pieces; coupons are not embossed. Inspect the sliced screw
bores, gussets and ribs before printing. Print settings/material are not yet
qualified; record them with the fit result rather than assuming universal fit.

1. With an unassembled extrusion and the actual hardware, try the three rib
   coupons. Choose a fit that seats flat without forcing or noticeable rocking.
2. Using the seat coupons, check that the screw head fits the recess, the tool
   reaches the head, and the screw clamps the coupon without bottoming out.
   Inspect actual thread engagement; a screw that starts is not sufficient proof.
3. Test the complete bracket between two extrusions. Check face seating,
   squareness, tool access, and movement under hand loading.
4. If these checks pass, print a second bracket and assemble one three-member
   corner. Check twisting/racking before producing the other sixteen brackets.
5. Load slide-in nuts for later accessories before closing inaccessible ends.

Use longer screws if adequate engagement requires them. Do not thin the seat
solely to accommodate an 8 mm screw without checking the resulting printed part.
No payload capacity or physical-fit claim is made by the CAD validation.

## Build, output and review

Source: `build.py`. Follow `docs/development.md` and run it with the pinned
FreeCAD Python in a separate process with an isolated `FREECAD_USER_HOME`.
Require `generated/enclosure/r009-printed-joints/validation.json` status `pass`.
The builder checks solid validity, the 13 stock lengths, frame dimensions,
bracket contacts and interference against the nominal frame, closed STL meshes,
and native ZIP integrity/reopened shapes. Native and STL hashes are recorded.

Outputs under `generated/enclosure/r009-printed-joints/`:

- `stock500-frame-r009.FCStd`: assembled frame and 18 orange brackets.
- `joint-fit-trials-r009.FCStd`: one bracket plus five separate fit coupons.
- Six individual `.stl` files: print trials only, not a production batch.
- `assembly.png`, `fit-trials.png`, `validation.json`: review and checks.

`open.FCMacro` opens the two saved documents for the requested review and
preserves unrelated work. Build documents are saved and closed. Before a rebuild,
preserve any unsaved desktop edits and avoid competing owners of the same file.
