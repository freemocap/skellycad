"""Save the complete four-material model with its uncut original-surface reference."""
from pathlib import Path
import sys,json,zipfile,hashlib
import FreeCAD as A
import FreeCADGui as G
import Mesh
from PySide import QtWidgets
ROOT=Path(__file__).resolve().parents[4]
GEN=ROOT/'generated/eye-tracker/body-registration/r009'
sys.path.insert(0,str(ROOT/'tools/cad'))
from process_lifecycle import finish_isolated
try:
    G.showMainWindow();G.getMainWindow().hide()
    QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
    d=A.newDocument('StreetRatR009')
    names=['Body and skin','Base plate','White eyes','Black pupils']
    colors=[(.565,.576,.6),(.835,.208,.196),(1.,1.,1.),(.067,.067,.067)]
    for i,(name,color) in enumerate(zip(names,colors)):
        obj=d.addObject('Mesh::Feature','Material'+str(i))
        obj.Label=name;obj.Mesh=Mesh.Mesh(str(GEN/f'local-part-{i}.ply'));obj.ViewObject.ShapeColor=color
    original=d.addObject('Mesh::Feature','OriginalSurface')
    original.Label='Original uniformly scaled surface - reference (hidden)'
    original.Mesh=Mesh.Mesh(str(GEN/'body-original-local.stl'));original.ViewObject.Visibility=False
    d.recompute()
    target=GEN/'rat-original-proportions.FCStd';d.saveAs(str(target))
    with zipfile.ZipFile(target) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
    A.closeDocument(d.Name);d=A.openDocument(str(target))
    assert len(d.Objects)==5 and d.OriginalSurface.Mesh.isSolid()
    states={o.Label:o.Mesh.isSolid() for o in d.Objects}
    A.closeDocument(d.Name)
    (GEN/'native-validation.json').write_text(json.dumps(dict(filename=target.name,sha256=hashlib.sha256(target.read_bytes()).hexdigest(),saved_reopened_closed=True,solid_meshes=states,units='millimeter',skull_registration_included=False),indent=2))
except Exception:
    import traceback
    traceback.print_exc();finish_isolated(1)
finish_isolated(0)
