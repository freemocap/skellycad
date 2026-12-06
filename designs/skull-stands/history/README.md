# Skull Stands Revision History (R001–R007)

Preserved revision snapshots live in `r001/` through `r007/`. Print packets for
each revision remain in [releases/skull-stands/](../../../releases/skull-stands/).
For the active R008 candidate, see [the project README](../README.md).

## Summary of prior revisions

- **R007** ([src snapshot](r007/) · [release](../../../releases/skull-stands/r007/README.md)): Side-loading nut access, stems pre-oriented sideways with teardrop screw-passage crowns facing print-up, low M2.5 × 12 mm screw, locating key, and ballast layout.
- **R006** ([src snapshot](r006/) · [release](../../../releases/skull-stands/r006/README.md)): Rear-loading captured nut opposite skull muzzle; closed front/side surfaces; lateral mouse nickel pockets clearing the vertical M2.5 × 12 mm screw.
- **R005** ([src snapshot](r005/) · [release](../../../releases/skull-stands/r005/README.md)): Lowered captured nut into flared foot with straight vertical M2.5 × 12 mm screw (nut 2.5 mm above rat base, 3.5 mm above mouse base). Replaced rejected R004 angled passage.
- **R004** ([src snapshot](r004/) · [release](../../../releases/skull-stands/r004/README.md)): First two-piece base + stem design using a 25° rearward-leaning M2.5 × 25 mm socket cap screw and DIN 934 nut [@westfieldM25Nut; @westfieldSocketCapDimensions] with a rectangular anti-rotation key. Rejected because the high nut and angled passage complicated printing.
- **R003** ([src snapshot](r003/) · [release](../../../releases/skull-stands/r003/README.md)): Pronounced foot and cradle flares plus underside U.S. nickel ballast pockets (4 nickels / 20 g mouse, 8 nickels / 40 g rat; 21.21 × 1.95 mm nominal [@usmintNickelSpecifications]). Stem-only FEA at 1 mm mesh size (1 N vertical load, assumed E = 2000 MPa, ν = 0.35) reduced work-conjugate load-point deflection by 36.7% (mouse: 0.0681 mm vs 0.1075 mm in R002) and 40.5% (rat: 0.0259 mm vs 0.0436 mm in R002).
- **R002** ([src snapshot](r002/) · [release](../../../releases/skull-stands/r002/README.md)): Added junction flares (+65% bottom, +35% top) to R001 monolithic oval bases (66 × 52 × 8 mm mouse; 88 × 68 × 9 mm rat; 75 mm skull height). Stem-only FEA at 1 mm mesh size reduced deflection from 0.1167 to 0.1075 mm (mouse, -7.9%) and 0.0470 to 0.0436 mm (rat, -7.4%).
- **R001** ([src snapshot](r001/) · [release](../../../releases/skull-stands/r001/)): Initial monolithic oval display stands fitted to R23 mouse skull (`2057e1ab4cc4a6ea84a520e53cb4ef68c604db09abfa9b3ccce6afc3aff54f69`) and R02 fused rat skull (Thingiverse 469391, CC BY-SA 3.0).
