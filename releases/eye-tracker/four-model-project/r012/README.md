# Four-model project R012: mouse face and larger pupils

**Withdrawn for rat-skull use:** this revision inherits the reconstructed rat skull. Use the [R013 preserved-anatomy project](../r013/README.md). The mouse skull surface was preserved; the rat skull was not.

[Download the U1 3MF](Mouse-and-rat-four-models-U1.3mf) · [Mouse face comparison](mouse-face-comparison.png) · [Whole project preview](project-preview.png) · [Geometry](validation.json) · [Saved-file check](saved-project-check.json) · [Slice check](slice-validation.json)

This revision smooths the full mouse's muzzle and cheeks to remove the obsolete sculpted eye bumps and reconstruction ridges. Eye and plate positions remain fixed. The largest changed source vertex moves 1.013 mm; all sampled mouse skull vertices remain enclosed before and after the change. The ears, nose tip and body behind the head are protected from smoothing.

Black pupil regions are enlarged slightly on the full mouse, mouse skull and rat skull. Each existing black region is expanded by 1.18 around its centroid and clipped to the unchanged eye exterior; the remaining volume stays white. The full rat is unchanged. The skull jaws, permanent print connections and prior registration limitations remain as documented in [R011](../r011/README.md).

All four assemblies remain on one Snapmaker U1 plate, in millimeters at 100% scale. Slots are gray body/bone, red plate, white eyes and black pupils. The 16 saved material meshes pass watertightness, winding and manifold checks. Each assembly is connected; material overlap is below 1e-4 mm3. A single split operation partitions the revised eye colors, avoiding numerical artifacts from repeated coincident-surface cuts.

Snapmaker Orca 2.4.1 sliced the exact saved arrangement with four objects and four tools: 414 layers, estimated 9 h 17 min 16 s and 162.32 g. Deposited endpoints remain within the U1 bed. The existing exclusion-triangle and non-finite Voronoi diagnostics recur, but the slicer exits successfully and the independent path check passes. Physical printing and support removal remain untested. Open as a project and retain the multipart assemblies at 100% scale.

Source: `designs/eye-tracker/studies/r012-mouse-face-pupils/`. R011 and all anatomical sources remain preserved. No native FreeCAD documents were opened or modified.
