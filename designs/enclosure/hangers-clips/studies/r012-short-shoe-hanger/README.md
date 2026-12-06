# R012 short cold-shoe hanger

First-print prototype for the underside of a top 80/20 20-2020 crossbar.
The bottom is a **female cold-shoe receiver**: insert the user's metal shoe
adapter with its male tripod screw pointing down. No tripod thread is printed.
This independent accessory preserves R011 and all earlier frame studies.

The rail contact plane is 30 mm above the shoe support surface. The top plate
is 60 × 20 × 5 mm, with two M5 clearance holes 44 mm apart along the rail.
A 4.8 mm-wide, 1.2 mm-high locating rib enters the nominal 5.26 mm slot opening;
it is not the load-bearing attachment [@eightyTwentyProfile2020Enclosure].
Slide-in T-nuts carry the load. The counterbores leave 2.5 mm screw seats for the
purchased M5 × 8 hardware; actual nut engagement must be checked
[@eightyTwentyBolt753581R009].

## Receiver and hardware

SmallRig's drawing gives a nominal receiver width of 18.8 mm and a male foot
width of 18.5 mm with 1.9 mm thickness [@smallrigColdShoeR012]. This prototype
uses a 19.0 mm-wide × 2.4 mm-high channel, a 13.5 mm throat and 1.5 mm retaining
lips. It assumes an 18.5 × 18.5 × 1.9 mm foot with a neck at most 12 mm wide;
the foot length and neck are design assumptions, not measurements of your adapter.
The adapter needs its own locking wheel to remove play.

Required hardware: two M5 × 8 button-head screws with matching slide-in T-nuts,
one M3 × 35 through-bolt and M3 locking nut, and your metal cold-shoe-to-tripod
adapter. The transverse M3 bolt is the removable entry stop, not a clamp.
The closed rear wall prevents the shoe from sliding out the other end.

1. Print the STL as a fit prototype. Its side-down orientation keeps the drop
   and lips within the layer planes. Inspect the slicer's support preview for
   the plate overhangs and horizontal holes; keep support scars out of the shoe channel.
2. Remove support and check the channel with the unloaded adapter. Do not force
   the foot. Check that its locking wheel can tighten against the lips.
3. Feed the two T-nuts into the crossbar and secure the hanger underneath it.
   Check screw engagement and ensure neither screw bottoms out before clamping.
4. Slide the adapter through the open end until seated, tighten its locking wheel,
   then insert the M3 cross-bolt and locking nut. The bolt must block withdrawal.
5. Check retention and stiffness with a supported camera before hanging it freely.
   This geometry has no established load rating or demonstrated physical fit.

## Files and verification

- [Builder](build.py) contains editable dimensions in millimeters.
- [Open in existing FreeCAD](open.FCMacro).
- [Printable STL](../../../../generated/enclosure/r012-short-shoe-hanger/short-shoe-hanger-r012.stl).
- [Native model](../../../../generated/enclosure/r012-short-shoe-hanger/short-shoe-hanger-r012.FCStd).
- [STEP](../../../../generated/enclosure/r012-short-shoe-hanger/short-shoe-hanger-r012.step).
- [Validation](../../../../generated/enclosure/r012-short-shoe-hanger/validation.json).

The native file includes hidden nominal adapter and retaining-bolt envelopes;
only `PrintableHanger` is exported. CAD checks cover valid solids, nominal foot
insertion, front/rear/downward capture and M5 screw/tool access. Native ZIP/reopen
and STEP roundtrip passed. These checks establish geometry, not print strength,
actual hardware fit or camera stability. Final drop length remains undecided.
