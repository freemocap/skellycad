# Four-model project with the original matched EB02 rat assembly

Use `Mouse-and-rat-four-models-U1.3mf` for the combined four-model project. Use `Original-RAT-R32-EB02-Snapmaker-U1.3mf` for the byte-identical original standalone rat project. Its SHA-256 is `a38e24c9355e60872f8e55cff0a8825a677384e99b2625bab1a34e476eaa419b`, matching the preserved EB02 final-files manifest.

The rat is the complete saved **RAT-R32-EB02** print assembly: Skull-and-bridge, Sclera, Cornea, and Baseplate. Keep these matched parts together. The 3.375 mm outer eye beam surrounds a continuous 2.4 mm white core, joined to both sclera bodies. The white material is one connected watertight component. The filled skull, jaw, registered eyes and lowered baseplate all come from this same saved project.

No geometry was generated, repaired, filled, cut, smoothed, remeshed or substituted. The combined project changes only the common translation on the print bed and material assignments: gray skull/beam, red plate, white sclera/core, black corneas. It retains every source vertex and face, up to text serialization tolerance. The other three assemblies are unchanged. Units millimeters, scale 100%, Snapmaker U1 0.4 mm nozzle. The rat assembly uses 100% rectilinear infill.

`validation.json` records source lineage, placement and units. `saved-project-check.json` checks the saved 16 meshes. `slice-validation.json` records the actual completed slice when present; physical printing remains untested. R014, R015 and R016 are withdrawn for this request: none retained the correct complete EB02 beam/core assembly.

![Exact saved beam geometry](eb02-beam-proof.png)

![Four models](project-preview.png)

Source attribution: Rat skull + mandible, scienceminer, Thingiverse 469391, Creative Commons Attribution Share Alike as supplied. Retain LICENSE-source.txt.
