# Notebook Corner Stay (R002) — Print & Post-Processing Guide

## 1. Slicing & printing on Snapmaker U1

1. Open [notebook-corner-stay-252mm-pair-u1.3mf](../exports/notebook-corner-stay-252mm-pair-u1.3mf) in **Snapmaker Orca** (slice at **100% scale** — built natively for the `252 mm` Semi-B5 edge).
2. Verify the loaded filament slots match:
   - **Slot 1:** Red PLA (sacrificial `0.12 mm` 1-layer pocket separator + `0.40 mm` pull-tab)
   - **Slot 3:** Yellow TPU 95A (feathered top flap + 5 micro captive rivet feet)
   - **Slot 4:** Green PETG HF (`0.28 mm` rigid flat base, `0.16 mm` feathered desk edge)
3. Confirm key slicer settings (pre-configured in the `.3mf`):
   - `0.16 mm` initial layer height + `0.12 mm` layer height (exact 6-layer stack-up reaching `0.76 mm` peak)
   - `65 °C` harmonized textured PEI bed temperature across active slots
   - `enable_support = 0`, `brim_type = no_brim`
   - `interlocking_beam = 0` (kept off so Orca does not stitch the sacrificial PLA separator into the pocket; PETG-to-TPU bonding is enforced mechanically by the 5 CAD captive rivets)
   - `enable_prime_tower = 1`, `ooze_prevention = 1`
4. Slice and print all four corner stays (~1.0 g total filament for all 4 after peeling the PLA tabs).

## 2. Post-processing (removing the PLA separator)

1. Let the build plate cool completely before peeling so the `0.28 mm` PETG base stays dead-flat.
2. Hold the corner stay flat on the desk with one hand, grip the protruding **red PLA pull-tab** (with fingers or tweezers), and pull straight out along the diagonal.
3. The `0.12 mm` internal PLA layer slides out cleanly, leaving a whisper-thin, credit-card-flat pocket (`0.76 mm` peak, `0.16 mm` outer desk edge, `0.24 mm` paper lip).

## 3. Use on a Kokuyo Campus notebook

Slip one stay onto each of the four corners of your notebook cover (or cover + curled pages). The shallow `~10°` outer desk ramp and `~3.4°` paper-side feather ramp let your palm glide smoothly from the desk across the corner onto the page without feeling a ledge.

*Validation status: CAD B-Rep, watertight STL, overhang, and `.3mf` archive checks passed; physical print release and paper fit remain untested until printed.*
