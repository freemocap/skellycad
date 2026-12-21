---
name: cad-dfm-review
description: Apply SkellyCAD's engineering DFM, multi-material PETG+TPU snap-fit, Snapmaker U1 .3mf verification, visual self-audit, and FreeCAD desktop showcase standards on any CAD design, revision, 3D-printing, or hardware review task.
---

# SkellyCAD CAD DFM and pre-handoff self-audit

Use this skill whenever you design, modify, export, slice-package, or review
3D-printed or COTS-mating CAD hardware in SkellyCAD. Read
[docs/cad-dfm-standard.md](../../docs/cad-dfm-standard.md) for full details and
[docs/development.md](../../docs/development.md) for FreeCAD session rules.

## Workflow (execute in order; do not skip gates)

### 1. Ground before modeling
1. Locate and import actual vendor COTS STEP models (for example,
   `designs/enclosure/shared/hardware_8020.py`) rather than relying on nominal
   dimensions.
2. If designing snap-fits, compliant mechanisms, or multi-material joints,
   verify textbook polymer/FDM DFM constraints first (strain limits, overhang
   angles, print-layer anisotropy, elastomer compression `15–25%`).
3. Choose the print orientation **first** to maximize symmetry (such as $C_{3v}$
   along `(1, 1, 1)` for 3-way corners), avoid unsupported overhangs in TPU
   (`<= 45°`), and avoid Z-axis cantilever bending in rigid PETG.

### 2. Engineer clean, finished geometry
1. Standardize fasteners, bore depths, and tool access across all ports; check
   flush head seating under elastomer clamping compression.
2. Keep exterior faces solid and unbroken when mating parts clip internally
   (`>= 1.15 mm` solid outer skin).
3. Mechanically interlock PETG and 95A TPU with buried T-channel / dovetail
   anchors and stepped captive collars.
4. Apply industrial-design finishing before exporting: fillet exterior spines,
   tips, and pyramid ribs; chamfer counterbore entries and mating lip reveals;
   use multi-section pill/lozenge lofts for beads, divots, and alignment keys
   (zero abrupt 90° chopped block ends); inset TPU pads inside COTS rail corner
   radii to avoid checkerboard edges and spillover.

### 3. Run mandatory automated verification gates
Do not proceed to rendering or handoff until every assertion passes:
- Single valid B-Rep solid per rigid body, `< 1e-5 mm³` PETG/TPU overlap, and
  watertight `mesh.isSolid()` STLs (`0` non-manifold edges).
- `0.000 mm³` interference against official COTS STEP models (rails, screws,
  T-nuts) in clamped and uncompressed states.
- Full assembly-trajectory sweep along the insertion axis (`0.000 mm³` rigid
  collision at every step; clear seating at `gap = 0`; target elastic TPU flex
  mid-snap).
- Triangulated mesh overhang audit on the print-bed orientation (outward
  triangle normals and centroids, probing below against both solids; target
  `0.00 mm²` air overhang > `55°` on TPU bodies).
- For `.3mf` plates (Snapmaker U1 / Orca): verify 3MF Production Extension
  layout, **globally unique `<object id>` across all `.model` files**, exact
  alignment to the user's loaded filament slots, harmonized bed temps,
  `interlocking_beam=1`, `enable_prime_tower=1`, `ooze_prevention=1`, and
  `Z_min = 0.000 mm` from mesh vertices.

### 4. Visually self-audit every render before showing the user
1. Render 3D views (combining all bodies into one `Poly3DCollection` per axes
   so painter's algorithm does not hide interior TPU), exterior back-face views,
   zoomed 2D cross-sections through every COTS plug, fastener, and snap seam,
   and a direct `.3mf` plate parse when exporting a plate.
2. Inspect every rendered PNG yourself with `read_file`. Hunt specifically for
   proud screw heads, clipped/missing pins or lugs, protruding base plinths,
   raw unfilleted cube edges, chopped feature ends, or overlapping labels. Fix
   every issue you find and re-render before presenting to the user.

### 5. Desktop FreeCAD showcase & repo handoff
1. When opening work in FreeCAD for user review/screenshots, create a grouped,
   color-coded multi-station showcase (assembled with translucent COTS parts,
   exploded mating seam, standalone print-bed orientations), style with
   `Flat Lines` via `tools/cad/open_in_running.py --expected-pid <PID>`, and
   verify `GuiDocument.xml` + ZIP integrity.
2. Promote verified exports to `exports/` and renders to `docs/images/` before
   linking them (never link into `generated/`).
3. Run `python -B tools/catalog.py --write`, `python -B tools/audit.py`, and
   `python -B -m unittest discover -s tools -p "test_*.py" -v`, and state
   honestly that CAD/DFM checks passed while physical print fit remains
   untested until printed.
