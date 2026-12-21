# CAD Design for Manufacturing and Pre-Handoff Audit Standard

Apply this standard to all 3D-printed, multi-material, and COTS-mating hardware
designs in SkellyCAD. Complete every applicable design rule and automated check
before presenting a candidate part, assembly, or `.3mf` plate to the user.

## 1. Ground the design before writing geometry

Complete these checks before you write CAD code:

1. **Use real COTS STEP models, not nominal dimensions.** Whenever vendor CAD
   exists (for example, `designs/enclosure/references/8020-cots/`), import and
   verify against the actual STEP solids (rail slot lips, core webs, corner
   radii, screw head heights, and T-nut envelopes). Record vendor provenance in
   the project's `references/` directory.
2. **Look up plastic and elastomer DFM references when sizing functional joints.**
   Before picking snap-fit undercuts, lead-in angles, wall thicknesses, or
   interlock dimensions, verify established FDM and polymer design guidelines
   (such as Covestro/BASF snap-fit rules, allowable strain limits, and
   material-specific overhang limits). Do not guess tolerances or wing snap
   geometry.
3. **Standardize fasteners, FDM bore shrinkage, and tool access across mating ports.**
   Keep screw length, seat thickness, counterbore diameter, and driver access
   consistent across a part family. Compensate small internal circles on a
   `0.4 mm` nozzle for `~0.25–0.30 mm` FDM shrinkage (for example, `Ø5.80 mm`
   CAD clearance in PETG, `Ø5.10 mm` CAD gentle finger-grip in 95A TPU, and
   `Ø10.40 mm` CAD counterbore for a `Ø9.50 mm` M5 BHSCS head). Account for
   elastomer compression when checking flush fastener heads (for example, an
   M5×8 BHSCS with a `2.75 mm` head sitting flush when a `2.80 mm` PETG+TPU seat
   compresses to `2.45 mm`).

## 2. Design for manufacturing and print orientation first

Choose the print orientation before finalizing feature geometry, not as an
afterthought.

- **Exploit natural part symmetry for orientation.** For 3-way symmetric parts
  (such as 2020 enclosure corners), prefer a $C_{3v}$ 3-fold symmetric print
  orientation along the `(1, 1, 1)` assembly axis rather than printing flat on
  one wing. Symmetric orientation gives identical print quality across all arms,
  turns horizontal overhangs into `35.3°` self-supporting walls, points indexing
  plugs and alignment keys upward (`+35.3°`), and eliminates flat counterbore
  bridges and teardrop distortion.
- **Enforce zero unsupported TPU overhangs.** Flexible 95A TPU droops and
  strings on overhangs steeper than `45°`. Keep TPU functional surfaces (snap
  grooves, alignment keys, cushions) at `<= 45°` from vertical, targeting
  `0.00 mm²` unsupported air overhang above `55°` in the mesh overhang audit.
- **Avoid asymmetric overhang hacks.** Do not use brute-force horizontal plane
  chops to make unprintable protrusions self-supporting when changing print
  orientation or feature geometry produces clean, symmetric parts.
- **Design PETG + 95A TPU snap-fits for elastomer compression, not Z-layer bending.**
  - Do not print rigid PETG cantilever snap arms vertically along the Z-axis
    (inter-layer delamination risk).
  - For PETG-to-TPU bead-and-groove snaps, orient the mating wall parallel to
    the assembly axis (`0°` vertical on the print bed). Use a rigid PETG bead
    with `30°–45°` lead-in and `45°` detachable return ramps compressing a
    mechanically anchored 95A TPU cushion (`>= 2.5 mm` thick) by `15–25%`
    (`0.45–0.65 mm`) during snap-in, with `0.20 mm` clearance when seated in
    the matching TPU divot.
- **Keep exterior skins unbroken unless through-features are requested.** For
  internal clips or mating seams, preserve continuous outer skin thickness
  (`>= 1.15 mm` solid PETG) rather than punching holes or protruding tabs
  through the outside of an enclosure corner.
- **Mechanically interlock dissimilar filaments.** PETG and 95A TPU require
  buried T-channel or dovetail anchor bars and stepped captive collars in
  addition to slicer `interlocking_beam=1`. Never rely on flat face-to-face
  contact alone.
- **Build purposeful test coupons.** When creating a fit-test coupon, model a
  dedicated, symmetric single-interface fixture that isolates the features
  being tested. Never export a truncated boolean chop of a full part as a test
  coupon.

## 3. Industrial-design finish (no raw boolean cubes)

Before exporting any candidate part, audit every visible edge and transition:

- **Break raw boolean edges.** Apply purposeful fillets and chamfers to
  exterior corner spines (`R1.5–2.5 mm`), wing tips (`R2.5–3.0 mm`), inner
  pyramid ribs (`R2.0–2.5 mm`), counterbore entry rims (`0.5–0.7 mm` chamfer),
  and mating lip perimeters (`0.6–0.8 mm` shadow-reveal chamfer).
- **Taper feature ends smoothly.** Use multi-section lofts or chamfered ends
  for snap beads, snap divots, T-slot alignment keys, and rail-end plugs. Never
  leave abrupt `90°` chopped block ends sticking out of a wall.
- **Eliminate protruding steps and checkerboard seams.** Make beveled print
  bases flush with adjoining exterior faces (no mushroom knobs or jagged
  plinth steps). Inset multi-material rail pads cleanly inside COTS rail corner
  radii (for example, `0.50 mm` inset inside 80/20 `R1.5 mm` corners) to avoid
  non-manifold checkerboard edges and blocky spillover.

## 4. Mandatory automated verification gates

Every CAD build script must run and pass these automated assertions before
rendering or handoff. Stop and fix the root B-Rep geometry if any gate fails:

1. **B-Rep and mesh integrity:** Each rigid part is a single valid solid
   (`isValid()` and `len(Solids) == 1`), multi-material PETG/TPU overlap is
   `< 1e-5 mm³`, and every exported STL passes `mesh.isSolid()` with `0`
   non-manifold or open edges.
2. **Official COTS interference check:** `0.000 mm³` interference against all
   imported COTS STEP solids (extrusions, screws, T-nuts) in both clamped and
   uncompressed states, plus expected positive thread-grip overlap where
   captive TPU collars intentionally grip screw threads.
3. **Assembly trajectory sweep:** Translate mating parts across the full
   insertion path (for example, `gap = 0.0` through `40.0 mm` along the actual
   assembly axis). Assert `0.000 mm³` collision against COTS hardware and
   rigid-to-rigid mating walls at every sample. For snap-fits, assert clear
   seating at `gap = 0` and target elastic TPU flex volume mid-snap.
4. **Triangulated mesh overhang and bed-stability audit:** Audit
   downward-facing air overhangs on the actual print-bed orientation using
   triangulated mesh face normals and triangle centroids (never
   `Face.CenterOfMass`, which lands inside holes on annular rings, and never
   unoriented `normalAt` without checking `Face.Orientation`). Check outward
   normal `n.z < -sin(max_overhang_deg)` and probe `0.35 mm` below each
   triangle against both solids in a multi-material pair. On angled or
   symmetric orientations, also compute and assert the flat `Z < 0.05 mm`
   bed-contact area (targeting a base stance comparable to part height and
   `>= 400 mm²` of rigid PETG perimeter contact so top-heavy parts cannot tip
   during printing).
5. **Multi-material `.3mf` archive audit:** When exporting Orca / Snapmaker U1
   `.3mf` project files:
   - Use the 3MF Production Extension (`3D/Objects/*.model`,
     `3D/_rels/3dmodel.model.rels`, `Metadata/model_settings.config`,
     `Metadata/project_settings.config`).
   - Verify with an XML parser that every `<object id>` is **globally unique**
     across `3D/3dmodel.model` and all `3D/Objects/*.model` files, and matches
     `<part id>` in `Metadata/model_settings.config` 1-to-1. Duplicate IDs
     across sub-model files cause Orca slicers to duplicate the wrong mesh.
   - Align `Metadata/project_settings.config` to the user's actual loaded
     printer filament slots, harmonize bed temperatures across active materials,
     and verify `enable_support`, `interlocking_beam`, `enable_prime_tower`,
     `ooze_prevention`, and brim settings match the part's print requirements.
   - Verify `Z_min = 0.000 mm` for every plated object using actual mesh vertex
     minima (not FreeCAD `BoundBox.ZMin`, which includes tessellation padding).

## 5. Mandatory visual self-audit and FreeCAD review handoff

Never hand off geometry without visually inspecting it yourself first:

1. **Render multi-angle and cross-section audit plots.** Render:
   - Print-bed 3D views of every part using a **single combined**
     `Poly3DCollection` per axes (separate collections cause `matplotlib`
     depth-sorting bugs that hide interior TPU pads behind PETG).
   - Exterior back-face views confirming unbroken outer skin and flush lips.
   - Key 2D cross-sections slicing directly through COTS plugs, fasteners,
     TPU interlocks, and snap seams.
   - When shipping a multi-part `.3mf` plate, parse and plot the plate layout
     directly from the `.3mf` archive to confirm placement and zero duplicates.
2. **Inspect every PNG with `read_file` before replying.** Actively look for
   proud screw heads, clipped/missing pins or lugs, jagged steps, protruding
   plinths, raw unfilleted corners, or overlapping plot annotations. Fix every
   visible defect and re-render before showing the user.
3. **Provide a color-coded desktop FreeCAD showcase when requested.** Group
   assembled COTS views (with translucent rails so internal plugs, keys, and
   T-nuts remain visible), exploded mating views, and standalone print-bed
   orientations in a single verified `.FCStd` under `generated/`. Apply
   material-matched colors and `Flat Lines` display mode via a macro submitted
   through `tools/cad/open_in_running.py --expected-pid <PID>`, confirm
   `GuiDocument.xml` is saved and `testzip() is None`, and close superseded
   task-owned review tabs while preserving unrelated user documents.
4. **Report validation honestly.** Distinguish passed CAD, STEP-interference,
   and mesh-overhang checks from physical print fit, brim release, and bench
   load tests, which remain untested until physically fabricated.
