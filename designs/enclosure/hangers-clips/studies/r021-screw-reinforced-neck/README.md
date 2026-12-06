# R021 screw-reinforced twist neck

Adds an M2.5 x 16 mm socket-head cap screw through the R020 twist head and neck,
ending in a captured M2.5 nut inside the stem. Both are shown in the user's kit.
The neck is not enlarged. This is an untested reinforcement candidate; metal
bridges the neck, but removing plastic and changing the head may introduce other
failure modes. Geometry validation does not establish increased strength.

## Hardware and geometry

Use one M2.5 x 16 screw and one M2.5 hex nut, without washers in this pocket.
The nominal socket head is 4.5 mm diameter and 2.5 mm tall [@accuM25CapR021].
The nut is modeled at 5 mm across flats and 2 mm thick [@pencomM25NutR021].
Measure the supplied parts before assembly; manufacturer tolerances and print
shrinkage are not accounted for by the nominal envelopes alone.

The 2.7 mm clearance bore passes through the neck. Screw head bearing is at
Z=34.7 mm, its top at 37.2 mm, 0.3 mm below the original twist-head top. An
open-sided 4.8 mm-wide saddle replaces a counterbore: a closed counterbore would
leave fragile walls beside this head. The rest of the head is retained, but the
head's outer surface is locally removed for this saddle. This revision therefore
requires another rail engagement test even though the neck exterior is unchanged.

A side-loading 5.3 mm-wide, 2.3 mm-high slot captures the nut below Z=21.2 mm.
The nut seats against the slot roof. The 16 mm screw tip reaches Z=18.7 mm,
0.5 mm below a nominal 2 mm nut seated against that roof. The bore ends at
Z=18.2 mm, leaving 0.5 mm nominal tip clearance. The nut pocket prevents rotation;
threads are metal-to-metal, so no printed thread or tapping operation is needed.
The small side slot is nut access, not the removed cable channel.

## Assembly and checks

1. Remove supports and check the bore, head saddle and nut slot without forcing
   hardware. Retain the shoe-entry M3 x 35 bolt from R020 separately.
2. Slide the M2.5 nut into the stem's side slot and align it with the vertical bore.
3. Insert the M2.5 x 16 screw from the top of the twist head and turn it into the nut.
   Stop when seated snugly; do not crush the plastic saddle or nut-pocket roof.
   No validated tightening torque is available.
4. Confirm that the head is recessed and the screw tip does not bottom out.
5. Test unloaded rail insertion, locking and resistance to reverse rotation.
   Test strength with the camera supported before relying on this hanger.

Do not substitute a longer screw without rechecking tip clearance. Shorter screws
may fail to engage the nut. This design intentionally uses the available M2.5
hardware rather than requiring uncertain lengths of smaller screws.

## Files and rebuild

- [Printable STL, plastic only](../../../../generated/enclosure/r021-screw-reinforced-neck/short-shoe-hanger-r021.stl)
- [FreeCAD with screw and nut references](../../../../generated/enclosure/r021-screw-reinforced-neck/short-shoe-hanger-r021.FCStd)
- [Reinforcement dimensions and checks](../../../../generated/enclosure/r021-screw-reinforced-neck/reinforcement.json)

Follow the R020 pipeline in this folder: `build.py` creates the base;
`prepare_final.py` joins the head and cuts the reinforcement features;
`finalize.py` writes the final native and STEP models. Use `review.FCMacro`
for desktop review. Do not print stage-one exports. Prior revisions are retained.

Checks cover one watertight plastic solid, screw-envelope clearance, nut side
insertion, screw containment within the original exterior, and unchanged neck
exterior apart from the central bore. The helical threads are not modeled;
nominal hardware envelopes establish fit, not thread engagement quality or strength.

The desktop opens a cutaway reference with the metal screw and nut visible.
`TwistInHanger` is the complete plastic solid; toggle it on and
`CutawayReference` off to inspect the full exterior. Print only the linked STL,
which excludes the reference hardware and cutaway. Native integrity/reopen,
STEP roundtrip and bibliography checks passed (214 references, zero errors;
eight bibliography tests).
