# Four-model mouse and rat project R011

**Withdrawn for rat-skull use:** this revision reconstructed the rat skull surface. Use the [R013 preserved-anatomy project](../r013/README.md). Retained only for lineage.

[Open the U1 3MF project](Mouse-and-rat-four-models-U1.3mf) · [Layout preview](project-preview.png) · [Geometry and provenance](validation.json) · [Saved-file check](saved-project-check.json) · [Slice check](slice-validation.json)

One plate contains four independently selectable multipart assemblies at 100% scale, in millimeters:

1. Full Topo mouse with base plate, from R004.
2. Full original-proportion Street rat with base plate and curled tail, from R009.
3. Mouse skull with both jaw halves, eyes and base plate, from the R23 connected-jaw print.
4. Rat skull with jaw, eyes and base plate, derived from the R010 overlay placement.

The shared Snapmaker U1 0.4 mm profile uses slot 1 gray body or bone, slot 2 red base plate, slot 3 white eyes and slot 4 black pupils/corneas. The inherited mouse skull colors are remapped to these shared slots. Open as a project; keep each assembly together and retain 100% scale. Four assemblies, 16 material meshes and one plate were verified from the saved file. All material meshes are closed and consistently wound. Each assembled model is connected, with no positive material overlap above 1e-4 mm3.

The full-body meshes and mouse skull geometry are preserved apart from rigid layout translations. The rat scan-derived skull mesh had open surfaces and disconnected fragments. Its separate print derivative uses 0.14 mm voxel sealing, enclosed-hole filling and light smoothing. Nine components smaller than 1 mm3 were omitted; two larger components were joined with a 1.6 mm diameter connection across a 0.315 mm gap. A 2.25 mm diameter internal eye bridge retains both eyes. These are permanent engineering connections, not anatomical tissue. The jaw is fixed, not articulated. The original skull reference is unchanged.

The rat skull uses the provisional R010 reference placement with the R009 sculpt-fitted eyes and plate. The package does not establish validated skull-to-eye registration or biological fit. Mouse R23 retains its previously documented jaw registration and permanent print connections.

Snapmaker Orca 2.4.1 sliced the saved layout with automatic arrangement and orientation disabled: four objects, four tools, 414 layers, estimated 9 h 18 min 27 s and 162.41 g total filament. Deposited XY endpoints span 8.211–261.394 mm and 9.445–266.494 mm, within the U1 bounds. Supports are enabled. The slicer emitted exclusion-triangle and non-finite Voronoi-vertex diagnostics but exited successfully and generated all four objects; the independent path check passed. Physical print strength, support removal and fit remain untested. No G-code is included in the delivery project.

Editable build and checks: `designs/eye-tracker/studies/r011-four-model-project/`. Prior releases and selected anatomy checkpoints are preserved.
