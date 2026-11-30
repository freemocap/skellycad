> WITHDRAWN: use [R017 with the exact complete EB02 assembly](../r017/README.md). This revision does not retain the requested eye beam and continuous white core.

# Four-model U1 project using the recovered filled rat skull

Open `Mouse-and-rat-four-models-U1.3mf` as a project. It contains the full mouse, full rat, mouse skull assembly, and rat skull assembly at 100% scale in millimeters, with gray anatomy, red base plate, white sclera and black corneas. Snapmaker U1, 0.4 mm nozzle. Rat skull assembly infill is explicitly 100% rectilinear. The other three meshes are unchanged from R014/R013.

## Existing skull recovered

The rat uses the saved **ET-RAT-SKULL-PRINT-R02** mesh, `rat-skull-mandible-fused-r02.stl`. SHA-256: `f865f739e290739afcfe2f2b3ef1b8e622042c08952acad6abd593d00db5e52f`. Its bytes match the original R02 validation record. An unchanged copy and that record are retained in `sources/`. This was the already-completed filled braincase with detailed scan surface and two 2.2 mm rear jaw bridges. No new skull filling, smoothing or remeshing was performed for this project.

R02 derives from the preserved standard aligned scan. The saved R12 rigid transform, originally applied to all source variants, places it in the atlas frame at scale 1.0. The exact hollow refined R14 reference remains separate; it is not the printable skull. The R14 registered eye geometry and original plate are retained. Two 2.25 mm local eye attachments and Boolean material-interface partitions integrate these parts; the existing skull fill and jaw connections are reused.

All 45 original R02 braincase probes pass in both the original file and the placed assembly. The gray skull is one connected watertight volume. See `validation.json` for the complete source, transform, attachment and material records; `saved-project-check.json` checks the serialized 3MF. `slice-validation.json` records the completed slicer check when present. Physical printing remains untested.

The earlier R014 package was watertight but hollow and does not satisfy the requested fill. The new fill attempt R015 was abandoned when the user reiterated that the solved mesh already existed. Use this R016 package.

![Actual assembly sections](filled-sections.png)

![All four models](project-preview.png)

Source attribution: Rat skull + mandible, scienceminer, Thingiverse 469391. Creative Commons Attribution Share Alike as supplied; retain `sources/LICENSE-source.txt` when redistributing.

Slicer check completed with exit 0: 414 layers, estimated 9 h 8 min, 164.38 g total. Four objects and four tools are present, and checked extrusion endpoints fit the bed. Rat skull toolpaths include internal solid infill and no sparse-infill feature. Other three model meshes compare unchanged against R014.
