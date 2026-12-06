# R024 accessible corner screws

The user corrected R023's short-arm requirement: screws must remain reachable
past an adjacent 20 mm rail after assembly. All four arms now project 30 mm
from their seating planes. Screw centres sit 24 mm beyond those planes, leaving
4 mm beyond a 20 mm obstruction. The final 4 mm of each arm remains a curved
insertion nose; the screw centre is 6 mm behind the tip and 2 mm before the nose.

The R023 flat underside remains: cap and horizontal tongue bearing faces share
Z=0. Cap thickness is 4.5 mm. Other interfaces remain unchanged: 4.8 mm neck,
7 mm head, 4.5 mm insertion depth, 2.5 mm pilot bores to tap M3 x 0.5, and
0.25 mm pilot-mouth chamfers. Use trial M3 x 6 set screws, not the purchased M5
hardware. R023's print orientation and R021's provisional slot-fit caveats apply.

## Access validation

Four straight cylindrical tool envelopes, 4 mm in diameter and 30 mm long,
start 0.3 mm outside the screw-entry faces. Each clears the connector and the
simplified assembled rails. Each also clears a conservative adjacent-rail
obstruction extending 20 mm from the seating plane by 2 mm. Hidden
`HexKeyAccess` objects in the assembly document make these corridors inspectable.
This validates straight shaft access, not an arbitrary driver handle or complete
L-key turning sweep. Actual profile fit and mechanical strength remain untested.

Native ZIP/reopen, single-solid validity, STEP round-trip volume within 1e-5,
watertight single-body STL, zero geometry below the bottom plane, simplified rail
interference, axial sliding samples and retaining-lip contact checks passed.

## Files

Source: `build.py`; desktop entry: `review.FCMacro`.
Outputs: `generated/enclosure/r024-accessible-corner/`.

- `four-tongue-corner-r024.FCStd`, `.stl`, `.step`.
- `slot-fit-coupon-r024.stl`, `.step`.
- `corner-assembly-r024.FCStd`, including hidden tool-access envelopes.
- `validation.json`, `mesh-validation.json`, `review.png`.

Earlier revisions remain unchanged. R024 is the current corner review candidate.
