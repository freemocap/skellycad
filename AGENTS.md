# SkellyCAD working context

Before creating or reorganizing design files, read docs/organization-guide.md.
Use the project/species/variant README to find current source and selection.
Keep routine edits in the existing source tree; preserve immutable checkpoints
and matched parts. Run pre-cleanup builders through the documented isolated
replay workflow. Record cleanup moves, retention decisions and verification.

When research or external technical sources inform a change, follow CITATIONS.md:
add the source to references.bib, cite its key beside the supported claim, record
review scope and run the bibliography checker and its tests before handoff.

Before CAD setup, builds, exports or desktop review, read docs/development.md.
Control and inspect FreeCAD through code: its Python API, macros, and the
repository's existing-session IPC or verified RPC bridge. Use code for document
loading, view changes, visibility checks, and image capture. Do not invoke
computer-use tools for FreeCAD or ask the user to authorize computer use for it.
If a code path fails, diagnose or repair that path; keep FreeCAD interaction
code-based. Follow docs/development.md for session ownership and preservation.
For every CAD task, follow its save-and-close policy: save work during the task
and close finished task-owned documents before handoff.
For eye-tracker work, read designs/eye-tracker/README.md and the species README.
Use that design's active-model.json to select a complete assembly and verify its
checkpoint hash before geometry changes or exports. Keep matched parts together.

Preserve supplied assets and accepted checkpoints. New revisions go beside the
baseline, with explicit units, lineage and interface validation. Historical
Mouse Hats and CAD Foundations remain replayable at their existing paths.

For migration audits or historical replay inputs, read docs/migration/README.md.
The old-cad-playground folder is the untouched import source; the user will
remove it after reviewing the migration. Work from the new repository paths.

For new or revised technical documentation and agent instructions, read
.agents/skills/clear-technical-writing/SKILL.md. Use its Google-style default,
with its precision check for setup, build, validation, export, and assembly
procedures. Use the full STE profile when the user or project requests it.
Keep discussion and design rationale natural and explanatory.

Use checkpoint, complete assembly, and matched parts consistently with the
design records. Distinguish the selected checkpoint from the latest revision,
and geometry validation from demonstrated physical fit. Preserve units,
identifiers, uncertainty, and checkpoint lineage. Apply editorial changes to
new writing and requested revisions; preserve historical records and accepted
checkpoints.

For camera-to-eye placement, species adaptation, or ribbon/support refitting,
read docs/eye-tracker-targeting.md. Use an explicit targeting recipe and validate
aim, fixed interfaces, ribbon collisions, arm seating and anatomy separately.

For new Pupil Labs eye-camera geometry or camera mock-ups, read
`designs/cameras/pupil-core-eye/README.md` and use its
`active-model.json` selection through `shared.camera.add_camera`. Verify asset
hashes and preserve the optical datum with the complete module. Existing species
checkpoints retain their selected geometry; adaptations require a new revision.

## Print optimization after initial geometry

Once the mounting interfaces and motion clearances are established, use a static
load comparison for load-bearing prints when stiffness or material use matters.
Follow the [worked saddle study](designs/enclosure/studies/r028-wide-saddle/README.md)
and use `tools/cad/solid_load_case.py` for a single solid under a vertical load.
Preserve the baseline, verify the fixture and force selections, compare deflection
and volume, and repeat the preferred design at a finer mesh size. Show the user
matched geometry snapshots and strain maps with a shared scale. Record the load
cases and physical behavior that still need a bench test.

When presenting CAD changes or quantitative engineering analysis, embed the actual geometry snapshots and computed plots in the chat. Show the revised part from an angle that reveals the requested interface. For stress comparisons use labeled units, loads and shared color scales. Include key assumptions beside the figures.
