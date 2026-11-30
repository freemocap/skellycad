from pathlib import Path
import json,hashlib,sys
import FreeCAD as A,FreeCADGui as Gui
from PySide import QtWidgets
R=Path.cwd();G=R/'generated/eye-tracker/body-registration/r019'
Gui.showMainWindow();Gui.getMainWindow().hide();QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
sel=json.loads((R/'designs/eye-tracker/rat/variants/binocular/review-model.json').read_text());source=R/sel['native_checkpoint'];assert hashlib.sha256(source.read_bytes()).hexdigest()==sel['native_sha256']
import MeshPart,numpy as np
D=G/'tracker';D.mkdir(exist_ok=True)
d=A.openDocument(str(source));rows=[]
for o in d.Objects:
 if o.TypeId!='Part::Feature' or not o.ViewObject.Visibility or 'OpticalAxis' in o.Name:continue
 if not hasattr(o,'Shape') or o.Shape.isNull() or not len(o.Shape.Faces):continue
 shape=o.Shape.copy();shape.Placement=o.getGlobalPlacement()
 mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.04,AngularDeflection=.15,Relative=False)
 verts,faces=mesh.Topology
 np.savez_compressed(D/(o.Name+'.npz'),vertices=np.array([[v.x,v.y,v.z] for v in verts]),faces=np.array(faces))
 rows.append(dict(name=o.Name,color=list(o.ViewObject.ShapeColor)[:3],triangles=len(faces)))
(G/'tracker-extraction.json').write_text(json.dumps(dict(source=str(source),sha256=sel['native_sha256'],objects=rows),indent=2))
print('Exported',len(rows),'visible solid hardware objects',flush=True)
A.closeDocument(d.Name)
assert hashlib.sha256(source.read_bytes()).hexdigest()==sel["native_sha256"]
sys.path.insert(0,str(R/'tools/cad'));from process_lifecycle import finish_isolated
finish_isolated(0)
