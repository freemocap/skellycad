# Notebook Corner Stay (R007 — Connected 252 mm Semi-B5 Edge Bars)

Pair of connected double-corner edge stays sized precisely to the **`252 mm` fore-edge** of a **Kokuyo Campus Semi-B5** (`JIS S 5504 6号`, `179 × 252 mm`, `ノ-3CBN-Y`) notebook on a **Snapmaker U1** (`0.4 mm` nozzle, `0.16 mm` uniform layers — slice at **100%**).

![Kokuyo Campus Semi-B5 Connected Corner Stay Pair R007 Audit](docs/images/hero.png)

## Why R007 eliminates tape

- **Exact Semi-B5 `252 mm` fit with slip/shrinkage give:** Inner pocket-to-pocket span is **`253.00 mm`** (`252.0 mm` official JIS S 5504 edge + `1.0 mm` combined slip give & PETG thermal-shrinkage allowance → prints at `~252.4–252.7 mm`).
- **Continuous `0.48 mm` PETG connecting ribbon:** Joins the mirrored Left and Right `55 × 55 mm` corners via a `10 mm` wide, `0.48 mm` (3-layer) flat PETG strip feathered down to `0.16 mm` along the outer desk edge. Both corners stay locked on the cover without painter's tape while laying completely flat.
- **Two complete 252 mm bars on one Snapmaker U1 plate:** Each bar measures `259.40 mm` outer-to-outer (fitting inside the `270.0 mm` U1 bed with `5.3 mm` margin per side) and leaves `Y = 190 .. 270 mm` open for OrcaSlicer's prime tower at `(13, 214.5)`.
- **Carries forward all R006 corner upgrades:** Deeper `6 mm` inward TPU arch, 4-layer (`0.64 mm`) domed TPU roof (`2.24 mm` peak), stronger `0.48 mm` grounded PLA spacers, and **10 baby tapered `Ø0.80 mm` PLA support pins per corner** (`0.16 mm` breakaway air gap below TPU).

## Promoted exports

- **Snapmaker U1 2-bar pair `.3mf` (Front + Back 252 mm edges, slice at 100%):** [notebook-corner-stay-252mm-pair-u1.3mf](exports/notebook-corner-stay-252mm-pair-u1.3mf)
- **Native FreeCAD file:** [notebook-corner-stay-r007.FCStd](exports/notebook-corner-stay-r007.FCStd)
- **Individual STLs (single connected bar):** [PETG 259.4 mm bar](exports/notebook-corner-stay-petg.stl) · [TPU 95A L+R corners](exports/notebook-corner-stay-tpu.stl) · [PLA L+R spacers w/ pins](exports/notebook-corner-stay-pla-release.stl)
- **BOM & print instructions:** [BOM.csv](BOM.csv) · [docs/assembly.md](docs/assembly.md)
