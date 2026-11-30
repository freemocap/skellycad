# R011: simple recessed three-way corner cube

The user replaced the proposed poeslacker adaptation with a simple cube and
three bolt passages. This independently constructed prototype does not scale,
modify or redistribute the downloaded source files. It uses the standard
end-on corner-cube arrangement, with the outside faces recessed so aluminum
rails establish the ground plane.

## Dimensions and assembly

The nominal corner occupies 0–20 mm in each axis. This part occupies 0.6–20 mm:
its three outside faces are recessed 0.6 mm, and its three mating faces stay at
20 mm. Its physical size is 19.4 by 19.4 by 19.4 mm. Hole axes remain at the
nominal rail centers (10 mm), not the center of the reduced block. Uniform
scaling or shrinking all six faces would change that registration.

Eight identically printed cubes join twelve uncut 500 mm rails into a frame
with a nominal 500 mm clear cube and 540 mm outside dimensions. Orient the
large head-access openings toward the outside and the small holes toward rail
ends. The assembly model verifies that the rails reach the ground plane while
the bottom connectors remain 0.6 mm above it. This assumes straight rails,
square ends and seated joints; it is not a floor-leveling mechanism.

There are three perpendicular 5.5 mm through-holes, 10 mm head-access pockets
and 2 mm bolt seats. The seat thickness provides room for all three screw heads
inside this small connector. The checked screw envelope is M5 by 8 mm with
9.5 mm head diameter and 2.75 mm head height, based on an ISO 7380-1 button-head
example [@accuM5ButtonR011]. Actual supplied hardware must be measured before
claiming fit. Do not substitute tall socket-cap or flanged heads.

**The rail ends must be tapped M5 by 0.8.** 80/20 lists that end-tap option for
20-2020 [@eightyTwentyProfile2020Enclosure]. The user's order screenshot showed
cut lengths, not end-tap machining; do not assume the purchased rails are
threaded. This joint does not use the slide-in T-nuts. With a 2 mm seat and
8 mm screw, nominal penetration into a seated rail is 6 mm; actual usable
thread engagement depends on chamfers and thread preparation. Check this on
the physical parts. The outer cube frame needs 24 end screws.

## First print

Print one `recessed-corner-cube-r011.stl` at 100% scale in millimeters. It is
translated to Z=0 with an outside access face on the bed. Check the slicer
preview around horizontal pockets and the thin annular bolt seats. Small
bridges and overhangs still depend on the printer/material; support settings
are not qualified. Remove any support that obstructs the screw paths.

Test three prepared extrusion ends and the actual screws. Verify that all
three end faces seat, all screws can be inserted and tightened, and the rails
rest on a flat surface without the connector touching. Check joint movement
before printing eight. This is a geometric prototype with no demonstrated
load capacity or racking stiffness; the 2 mm seats are not strength-tested.

## Source and outputs

`build.py` creates two native documents, an STL and a STEP under
`generated/enclosure/r011-recessed-corner-cube/`. Run with the pinned FreeCAD
Python in a separate process and isolated profile per `docs/development.md`.
Require `validation.json` status `pass`; the build closes its saved documents.

- `recessed-corner-cube-r011.FCStd`: single cube; optional hidden screw envelopes.
- `clear500-cube-frame-r011.FCStd`: twelve edge rails and eight corner cubes.
- `recessed-corner-cube-r011.stl`: single printable part, Z=0.
- `recessed-corner-cube-r011.step`: editable solid exchange, same print coordinates.
- `validation.json`: dimensions, head clearances, geometry checks and hashes.

Checks include solid validity, screw-head separation, insertion/tool access,
three-member contact at each corner, no connector/rail collisions, empty
500 mm clear volume, ground-plane setback, STEP round-trip, native ZIP and
reopened shape validity. Rail slots are illustrative; the tapped center bore
uses the thread major diameter without a helical thread model.

Earlier R010 remains unchanged. Mid-height rails, overhead crossbar and camera
mounts are not included in this core-frame demonstration and remain separate
accessories. `open.FCMacro` opens the core frame and single-cube review while
preserving unrelated user work.
