# Mouse face and pupil revision R012

The user requested slightly larger pupils on the rat skull and mouse, and removal of the mouse's lumpy facial features. R011 remains the preserved parent. R012 applies the pupil adjustment to the full mouse, mouse skull and rat skull. The full rat remains unchanged.

The black regions are expanded by a factor of 1.18 around each region's centroid, then intersected with the existing eye envelope. The remaining eye volume stays white. This is a cosmetic material-boundary adjustment; eyeball positions and outer surfaces remain fixed. The mouse skull's black corneal region retains its existing shape with this expansion.

The full mouse's muzzle and cheeks receive localized mesh smoothing. The nose tip, ears, body behind the head, plate and eye interfaces are protected. The original sculpted eye bumps and reconstruction ridges are removed without adding nostrils. All sampled skull vertices remain inside the assembled model before and after smoothing. This is a geometry check, not proof of biological fit.

`build.py` loads the hash-verified R011 3MF, preserves its four-object arrangement and four material slots, and exports the revised project. `verify.py` checks the saved project, `face_preview.py` shows the actual before/after face meshes, `preview.py` renders the whole plate, and `check_slice.py` checks the saved-layout U1 slice. Run these with the CAD tooling Python. No native FreeCAD document is opened or modified.

Output: `releases/eye-tracker/four-model-project/r012/`. Final evidence and print limitations are recorded beside the project. The rat skull retains the provisional R010/R009 alignment described in the R011 release.
