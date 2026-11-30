"""Save and close the two full review assemblies without touching desktop documents."""
from pathlib import Path
import sys,json,zipfile,hashlib
import FreeCAD as A
import FreeCADGui as G
import Mesh
from PySide import QtWidgets
ROOT=Path(__file__).resolve().parents[3];GEN=ROOT/'generated/skull-stands/r006';OUT=ROOT/'releases/skull-stands/r006'
sys.path.insert(0,str(ROOT/'tools/cad'))
from process_lifecycle import finish_isolated
try:
    G.showMainWindow();G.getMainWindow().hide();QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
    report={}
    for sp in ['mouse','rat']:
        d=A.newDocument(sp.title()+'Stand')
        for name,path,color in [('Base',GEN/f'{sp}-base.stl',(.39,.53,.57)),('Stem',GEN/f'{sp}-stem.stl',(.25,.32,.35)),('ScrewReference',GEN/f'{sp}-screw-reference.stl',(.85,.57,.22)),('NutReference',GEN/f'{sp}-nut-reference.stl',(.85,.57,.22)),('Skull',GEN/f'{sp}-skull-display.stl',(.91,.81,.60))]:
            o=d.addObject('Mesh::Feature',name);o.Mesh=Mesh.Mesh(str(path));o.ViewObject.ShapeColor=color
        for name,path,color in [('Caps',GEN/f'{sp}-caps-installed.stl',(.25,.32,.35)),('NickelsReference',GEN/f'{sp}-nickel-reference.stl',(.7,.7,.72))]:
            o=d.addObject('Mesh::Feature',name);o.Mesh=Mesh.Mesh(str(path));o.ViewObject.ShapeColor=color
        d.recompute();target=GEN/f'{sp}-skull-stand.FCStd';d.saveAs(str(target))
        with zipfile.ZipFile(target) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
        A.closeDocument(d.Name);d=A.openDocument(str(target))
        assert all(o.Mesh.isSolid() for o in d.Objects)
        A.closeDocument(d.Name)
        report[sp]=dict(native_file=str(target.relative_to(ROOT)),sha256=hashlib.sha256(target.read_bytes()).hexdigest(),solid_meshes=True,saved_reopened_closed=True)
    (GEN/'native-validation.json').write_text(json.dumps(report,indent=2))
except Exception:
    import traceback
    traceback.print_exc();finish_isolated(1)
finish_isolated(0)
