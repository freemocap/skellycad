> WITHDRAWN: use [R017 with the exact complete EB02 assembly](../r017/README.md). This revision does not retain the requested eye beam and continuous white core.

> WITHDRAWN for this task. Use [R016 with the recovered existing filled R02 skull](../r016/README.md). R014 is watertight but anatomically hollow.

# Four-model U1 project: solid registered rat skull

Open `Mouse-and-rat-four-models-U1.3mf` as a project in Snapmaker Orca. Units are millimeters, scale is 100%, and the printer profile is Snapmaker U1 with a 0.4 mm nozzle. The four material slots are gray body/skull, red base plate, white sclera and black cornea/pupil.

The project contains the full mouse, full rat, mouse skull with jaw/eyes/base plate, and rat skull with jaw/eyes/base plate. The first three assemblies are unchanged from R013. The rat uses the exact registered R14 checkpoint as its source, with its original eye positions and geometry. The immutable checkpoint was hash-verified before export. This does not substitute the later symmetric R16 skull or the withdrawn R011/R012 voxel reconstruction.

## Rat print derivative

The source has touching nonmanifold sheets. Separate the coincident vertex fans, then canonicalize them through manifold3d. No voxelization, smoothing, scaling or symmetrization is used. Local topology cleanup reduces the triangle count by 80; source-to-repair vertex distance is zero at the 99th percentile and 0.064873 mm maximum. This is a vertex-to-surface measurement, not a bound on every point of the surface.

Add local 1.6 mm jaw connections, 0.8 mm connections for small scan fragments, and 2.25 mm eye attachments. Preserve all anatomical components. Boolean-partition the four materials at their interfaces. The original scan surface detail remains; this is a closed print derivative, not an assertion that all thin anatomy will survive handling. "Solid" describes watertight volume geometry, not 100% infill.

The gray rat skull/jaw is one connected watertight volume. All four rat material meshes are watertight and positive-volume. The assembled union contains one substantial connected component; two numerical zero-volume shells are below 1e-18 mm3. The original base plate and registered eye envelope are retained. Original native documents remain unchanged and closed.

See `validation.json`, `saved-project-check.json`, and `geometry-validation.json` for source lineage, saved mesh readback and material checks. `slice-validation.json`, when present, records the current project's actual slicer check. Physical printing and handling remain untested.

![Actual project geometry](project-preview.png)

Snapmaker Orca completed the exact saved layout with exit 0: 414 layers, estimated 9 h 18 min, approximately 162.38 g across four materials. All four models and tools appear in the output. Extruding move endpoints stay inside the configured bed. The slicer emitted exclude-triangle diagnostics; this check does not establish physical print success.
