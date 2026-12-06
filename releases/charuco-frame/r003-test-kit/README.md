# ChArUco Edge Frame — R003 Tight Flush Test-Print Kit

Print-ready STLs (millimeters, grounded at `Z = 0`, max height **5.4 mm**, ~13 g total filament) for testing the tight `5.4 × 5.5 mm` flush perimeter trim on a real 4 mm corrugated plastic FreeMoCap ChArUco board.

## Files in this kit

| File | Qty | Purpose |
| --- | --- | --- |
| `01-flute-rail-tight-80mm.stl` | 1 | Open-flute edge rail (80 mm) with 4 stout smoothly tapered flute tongues and Y-sliding half-lap ends |
| `02-side-rail-tight-80mm.stl` | 1 | Closed-flute side rail (80 mm, zero fixed inward spikes) with overlapping half-lap ends and flush push-through pin slots |
| `03-corner-cap-tight-48mm.stl` | 1 | 90° corner cap (flipped flat so both half-laps rest on the bed); Leg X carries 2 stout tapered tongues, Leg Y is smooth with push-through pin slots |
| `04-push-lock-pin.stl` | 3 | Flush-head barbed side locking pins that push straight through the side rail / corner overlap into the outer Coroplast flute |
| `05-tongue-fit-gauge.stl` | 1 | 3-step Tapered Tongue Fit Gauge (**2.8, 3.1, 3.4 mm** root thickness, marked with 1–3 top pips) |

## Assembly order (clean single-axis motion)

1. Push the **Flute Rail (`01`)** straight into the open flutes (`+Y`).
2. Slide the **Corner Cap (`03`)** straight into the open flutes (`+Y`)—its Leg X half-lap lug glides into the Flute Rail's outer-edge pocket to lock X separation, while its smooth Leg Y glides past the side edge.
3. Place the **Side Rail (`02`)** straight onto the closed side edge (`+X`), overlapping Corner Leg Y's half-lap.
4. Push the **Locking Pins (`04`)** straight through the counterbored side slots (`+X`) into the outer flute to lock the corner, side rail, and board together flush.

## Slicing notes

- **Material:** PETG (recommended) or PLA for a quick indoor fit check; 0.20 mm layer height, 3 walls, 20% infill.
- **Supports:** Enable **Normal / Snug, On build plate only** for the tiny `1.1 mm` gap under the tapered flute tongues; the side rail, push pins, and half-lap undersides sit directly on the bed.
