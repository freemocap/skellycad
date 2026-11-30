# Skull transparency overlays R010

[Rat R009 overlay](../../../../generated/eye-tracker/body-registration/r010/rat-skull-overlay.png) · [Mouse R004 overlay](../../../../generated/eye-tracker/body-registration/r010/mouse-skull-overlay.png) · [Input provenance](../../../../generated/eye-tracker/body-registration/r010/provenance.json)

These are CAD transparency views from the full body, printed eyes, plate and anatomical skull meshes. Gold denotes skull; cyan denotes printed eyes; red denotes plate; pale gray denotes skin. Each sheet includes the complete animal and profile/top head details. The two sheets use independent framing, not a shared display scale. No geometry or print files were changed.

The mouse retains its existing R004/R002 registered skull alignment. The rat uses the R009 body and eyes, with the previous R43 skull reference translated by the R009 recorded eye-midpoint displacement. Its orientation and size remain unchanged. This provisional reference overlay does not establish rat skull containment, eye-orbit fit or anatomical accuracy. It intentionally exposes the relationship for review rather than deforming the body or skull to improve apparent fit.

The input 3MF and anatomical checkpoint hashes were verified. `render.py` records input hashes and the exact rat translation in the provenance file. Render using the CAD tooling Python. No FreeCAD document was opened or modified.
