# Capture Enclosure — Build and Assembly Guide

## Scope

The enclosure project is a modular 5-camera capture cube built from **17 uncut
500 mm lengths** of `80/20 20-2020` T-slotted aluminum extrusion [@8020Inc2020]
(`500 mm` clear interior, `540 mm` outer frame cube) joined by multi-material
**PETG + 95A TPU** structural hardware. For the illustrated interactive 3D
overview, exact BOM quantities, and complete printable pack, see the
**[FreeMoCap Camera Cube Enclosure Product Guide](../../../releases/enclosure/freemocap-camera-cube-enclosure/freemocap-camera-cube-enclosure.md)**.
No complete assembly has passed physical batch verification yet; verify print
fit on one `R074` corner pair, one `R075` trial plate, and one `R061` saddle
before batch-printing.

## Active candidate hardware

- **Multi-material PETG + 95A TPU structural joints (`exports/` & release pack):**
  - **`R074` Snapping 3-Way Inner + Outer Corners (`8×` pairs):** $C_{3v}$
    3-fold symmetric PETG shells with mechanically interlocked `1.50–1.75 mm`
    95A TPU damping liners, 4-lug T-profile `20-2020` end plugs, `40°`
    bead-and-groove edge snaps, and 12 standardized FDM-compensated `M5 × 8`
    (`80/20 75-3581`) ports with full-sided symmetrical TPU T-nut standoff &
    anti-rotation cradles ([r074-tnut-cradle-corners](../corner-joints/studies/r074-tnut-cradle-corners/README.md)).
  - **`R075` Sliding Mid-Rail Corner (`4×`) & Crossbar Double-T Wrap (`2×`):**
    One-piece PETG + 95A TPU brackets with full-thickness solid `4.86 × 3.40 mm`
    TPU center slot keys, compliant TPU T-nut cradles on all 12 ports, flush
    recessed `5.80 mm` (`6.50 mm` top crossbar) `M5 × 8` counterbores, and
    100% pure PETG Layer-1 bases ([r075-multimaterial-midrail-crossbar](../corner-joints/studies/r075-multimaterial-midrail-crossbar/README.md)).
- **Camera & accessory mounts:**
  - **`R061` Hinged Rail Saddle (`5×` standard; optional compact variant):**
    Drop-on 2020 rail saddle arm and swing jaw ([r061-wide-arm-pair](../rail-saddle/studies/r061-wide-arm-pair/README.md)).
  - **`R053` Snap-On Cold Shoes + Open-Loop Rail Clips (`3×`)** and **`R054` Tight Cable Clips (`8×`)**.
  - **`R001` TPU Cane-Tip End Stopper (optional accessory):** Slip-on 95A TPU rail bumper boot ([r001-tpu-cane-stopper](../end-stoppers/studies/r001-tpu-cane-stopper/README.md)).

## Print settings

- **Ready-to-slice Snapmaker U1 project packs (`exports/` & release `stls/`):**
  - **[`enclosure-core-single-copy-u1.3mf`](../exports/enclosure-core-single-copy-u1.3mf)** (`2` plates, `9` parts — `1×` copy of every core printed object: Plate 1 PETG + 95A TPU joints; Plate 2 pure-PETG saddle & clips).
  - **[`enclosure-full-build-u1.3mf`](../exports/enclosure-full-build-u1.3mf)** (`8` plates, `46` total parts — complete 17-rail 5-camera enclosure: Plates 1–4 `8× R074` corner pairs, Plate 5 `4× R075` mid-rails + `2× R075` crossbars, Plates 6–7 `4× R061` saddles, Plate 8 `1× R061` top saddle + `3× R053` shoes + `3× R053` open clips + `8× R054` cable clips).
- **Structural joints (`R074`, `R075` on Snapmaker U1):** Multi-material **PETG + 95A TPU** (`Slot 3 = 95A TPU`, `Slot 4 = PETG` in the included `.3mf` plates), `0.4 mm` nozzle, `0.2 mm` layer height, `4` wall loops, `30%` gyroid infill, `enable_support=0` globally (per-object build-plate-only tree supports enabled automatically on `R061` saddle arms), `interlocking_beam=1`, `enable_prime_tower=1`, `ooze_prevention=1`, `6 mm` outer PETG brim (`0.1 mm` gap), `70 °C` Textured PEI bed. Layer 1 is 100% pure PETG on all four multi-material parts.
- **Single-material mounts (`R061`, `R053`, `R054`):** PETG, `0.4 mm` nozzle, `0.2 mm` layer height, `4` perimeters, `≥25%` gyroid infill.
- **Units:** Millimeters at 100% scale.

## Assembly notes

1. **Trial-print first:** Print one `R074` corner pair (`r074-enclosure-tnut-cradle-corners-u1.3mf`), one `R075` trial plate (`r075-enclosure-midrail-crossbar-u1.3mf`), and one `R061` saddle pair to confirm `80/20 75-3581` M5×8 fit, TPU cradle retention, and rail sliding feel before batch-printing.
2. **Outer cube assembly (`8× R074`, `96× 75-3581`):** Pre-load the 12 `M5 × 8` screws loosely into each corner's captive `Ø5.10 mm` TPU collars and thread the `75-3581` T-nuts 2–3 turns so they sit squarely inside their TPU cradles atop the `1.90 mm` standoff pillows, snap inner + outer together, slide the `500 mm` rails straight onto the 4-lug end plugs, and tighten.
3. **Mid-rail ring & offset top crossbar (`4× R075` mid-rails, `2× R075` crossbars, `36× 75-3581`):** Push the 4 `R075` mid-rail corners onto the vertical posts (`Z = 270 mm`), seat the 4 mid-rails on the keyed TPU supporting wings, push `2× R075` crossbar wraps onto the top perimeter rails at `X = 167 mm` with the top crossbar seated in the TPU-lined throat, and tighten all bolts.
4. **Saddles, lights & cabling:** Clamp `5× R061` saddles (`4×` mid-rails + `1×` upright top crossbar), snap `3× R053` LED cold shoes onto `3×` open-loop `r053-open-rail-clip.stl` clips, and route USB3 leads through `8× R054` tight cable clips.

## Validation status

- **Geometry & CAD interference:** Complete 17-rail `R074 + R075` cube verified at `0.000 mm³` interference against official `80/20 20-2020` and `75-3581` STEP models; comparative FEA passed on studied parts.
- **Physical fit & structural bench test:** Untested; required before promoting to a selected assembly.
