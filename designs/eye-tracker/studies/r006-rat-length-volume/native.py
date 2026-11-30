"""Save the full anatomy review with the curled tail as a new native document."""
import hashlib,json,sys,zipfile
from pathlib import Path
import FreeCAD as A
import FreeCADGui as G
import Mesh
from PySide import QtWidgets
root=Path(__file__).resolve().parents[4]
out=root/'generated/eye-tracker/body-registration/r006'
sys.path.insert(0,str(root/'tools/cad'))
from process_lifecycle import finish_isolated
try:
    source=out.parent/'r003/rat-adult-fit-raised-plate.FCStd'
    assert hashlib.sha256(source.read_bytes()).hexdigest()=='7430c8df39ee569576c7b6bfc01c10662b935ccfc9d55062daff0be02c4b076c'
    G.showMainWindow();G.getMainWindow().hide()
    QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
    d=A.openDocument(str(source))
    d.FittedBody.Mesh=Mesh.Mesh(str(out/'rat-body.stl'))
    d.FittedBody.Label='Street rat - 225 mm and 367 cm3'
    d.recompute();G.activeDocument().activeView().fitAll()
    target=out/'rat-length-volume.FCStd'
    d.saveAs(str(target))
    with zipfile.ZipFile(target) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
    A.closeDocument(d.Name)
    d=A.openDocument(str(target))
    assert d.FittedBody.Mesh.isSolid() and d.Baseplate.Shape.isValid() and len(d.Objects)==7
    A.closeDocument(d.Name)
except Exception:
    import traceback
    traceback.print_exc()
    finish_isolated(1)
finish_isolated(0)

