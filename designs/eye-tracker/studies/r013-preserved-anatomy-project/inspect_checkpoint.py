from pathlib import Path
import FreeCAD as A
r=Path.cwd();p=r/'designs/eye-tracker/rat/anatomy/history/r014-registered-eyes/checkpoints/ET-RAT-REGISTERED-EYES-R14.FCStd'
d=A.openDocument(str(p))
for o in d.Objects:
    if hasattr(o,'Mesh'):print(o.Name,repr(o.Label),o.Mesh.CountPoints,o.Mesh.CountFacets, 'placement',o.Placement,flush=True)
A.closeDocument(d.Name)
