# Saved forward plate position on the filled EB02 skull

The plate moves by the saved R39 translation [9, 0, -0.7201341071587359] mm in skull coordinates. R43 retains that position. The source is the current R018 four-model project: filled EB02 skull, 3.375 mm outer eye beam, continuous 2.4 mm yellow core, and slots 1 red / 2 black / 3 white / 4 yellow. No replacement skull is generated.

The position-review 3MF moves only object 32 (rat skull baseplate). The other fifteen meshes, plate faces, layout, scale and material assignments are byte-identical to R018. This is a placement review, not a re-partitioned print release: the old plate seat remains and the new plate/skull overlap has not been Boolean-partitioned or sliced.

The tracker image uses visible solid hardware from hash-verified ET-RAT-LOWERED-CAMERAS-R43.FCStd, SHA256 25a7167c54f47cdbb681aa3eefd4388bed8fd0cb812d4e657177873d73a17447. Its reference skull and eyes are omitted; the actual filled EB02 print skull and eyes are shown instead. Source hardware is translated together into the print frame; no hardware is refitted. The R43 plate and translated EB02 plate bounds agree to within 0.000001 mm. Camera dummies, holders, clips, ribbons and carrier retain the saved source geometry and display colors. Physical fit is not demonstrated by this visualization.

The native checkpoint was opened read-only through the FreeCAD API in an isolated hidden session, hash-checked before/after and closed without saving. All generated meshes and extraction records are in generated/eye-tracker/body-registration/r019.

![Before and after](plate-position-comparison.png)

![With tracker](with-eye-tracker.png)
