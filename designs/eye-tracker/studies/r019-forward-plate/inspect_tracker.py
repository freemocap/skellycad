from pathlib import Path
import json,hashlib,sys
import FreeCAD as A,FreeCADGui as Gui
from PySide import QtWidgets
R=Path.cwd();G=R/'generated/eye-tracker/body-registration/r019'
Gui.showMainWindow();Gui.getMainWindow().hide();QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
sel=json.loads((R/'designs/eye-tracker/rat/variants/binocular/review-model.json').read_text());source=R/sel['native_checkpoint'];assert hashlib.sha256(source.read_bytes()).hexdigest()==sel['native_sha256']
d=A.openDocument(str(source));rows=[]
for o in d.Objects:
 if hasattr(o,'Shape') or hasattr(o,'Mesh'):
  rows.append(dict(name=o.Name,label=o.Label,visible=o.ViewObject.Visibility,type=o.TypeId,parents=[x.Name for x in o.InList],color=list(o.ViewObject.ShapeColor) if hasattr(o.ViewObject,'ShapeColor') else None))
(G/'r43-objects.json').write_text(json.dumps(rows,indent=2));print(json.dumps([x for x in rows if x['visible']],indent=2),flush=True)
A.closeDocument(d.Name)
sys.path.insert(0,str(R/'tools/cad'));from process_lifecycle import finish_isolated
finish_isolated(0)
