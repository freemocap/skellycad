# Four-model project R013 — restored registered anatomy

[Corrected 3MF project](Mouse-and-rat-four-models-U1.3mf) · [Actual geometry preview](project-preview.png) · [Source preservation report](validation.json) · [Saved-file comparison](saved-project-check.json)

This release supersedes R011 and R012 because their rat skull was reconstructed without authorization. R013 restores the preserved registered anatomy. The complete mouse and complete rat remain exactly as packaged in R012, including the requested mouse exterior cleanup.

## Four assemblies

1. Full mouse with base plate: unchanged from R012.
2. Full original-proportion Street rat with base plate: unchanged from R012/R009.
3. Mouse skull, jaw, original eyes and base plate: restored directly from the hash-verified R23 project, with its documented pre-existing jaw connections. No new skull edits or connections.
4. Rat skull and jaw: exact `ExistingSkull` object from the hash-verified R14 native checkpoint. Both sclerae and corneas are also extracted directly from R14. The original R43 base plate is included in its saved anatomical frame. It is not the raised skin-clearance plate from the full-body model.

The rat skull is the existing refined mesh rigidly registered to Ratlas-LH in R12 and preserved through R13/R14. It is not the atlas overlay, the later symmetric design derivative, or the R011 voxel reconstruction. The original R14 Hughes eye geometry and placement replace the larger sculpt-fitted globes used in R011/R012. The original black corneal regions are restored; no new pupil reshaping is applied to either skull assembly.

## Preservation checks

The R14 checkpoint SHA256 is `5a9495e51fc661f8e05590fc776eacbd2c366c92530c47074aa5c401a3a9cbf8`. The source file was verified before and after read-only extraction and closed without saving changes. `ExistingSkull` has exactly 49,487 vertices and 102,342 triangles. All five R14 mesh objects retain their topology and coordinates. Combining left/right eye parts changes only their container, not their surfaces.

The mouse R23 source project SHA256 is `be987bcc9baabaa99990e53dcb866e73e08d2662c0fa9177ffa5ce7a7bba4b40`. Its four original material surfaces are retained. All model groups receive only a common print-bed translation. The saved 3MF is read back and compared against the exact input arrays: identical triangle indices and coordinate differences below 1e-9 mm after accounting for placement/serialization. No voxelization, hole filling, smoothing, simplification, symmetry reconstruction, Boolean cutting of skulls, or new connections are performed.

## Printing status

One Snapmaker U1 0.4 mm project plate, millimeter units, 100% scale. Slots: gray body/bone, red plate, white sclera, black cornea/pupil.

The original rat skull contains open surfaces and disconnected anatomy. Those are preserved intentionally. Its skull/eye/baseplate group is not certified as one closed printable solid. Support and slicer interpretation require review; physical printing is untested. R011/R012 slice reports do not apply to this corrected project. No automatic mesh repair was run, and no G-code is supplied.

Source and extraction evidence: `designs/eye-tracker/studies/r013-preserved-anatomy-project/` and `generated/eye-tracker/body-registration/r013/`. Accepted checkpoints remain unchanged.
