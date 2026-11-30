"""Save one review per selected sculpt using the original checkpoint anatomy and plate."""
from pathlib import Path
import hashlib
import json
import sys
import zipfile
import FreeCAD as App
import FreeCADGui as Gui
import Mesh
from PySide import QtWidgets

root=Path(__file__).resolve().parents[4]
out=root/'generated/eye-tracker/body-registration/r002'
sys.path.insert(0,str(root/'tools/cad'))
from process_lifecycle import finish_isolated

def build():
    Gui.showMainWindow()
    Gui.getMainWindow().hide()
    QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
    inventory=json.loads((Path(__file__).resolve().parent.parent/'r001-body-registration/registrations.json').read_text())
    for sp,variant,sel,names,index in [
        ('mouse','monocular','active',['Skull','Eye1Sclera','Eye1Cornea','Eye2Sclera','Eye2Cornea','skull_mount_Baseplate'],3),
        ('rat','binocular','review',['RatDesignSkull','RatLeftSclera','RatLeftCornea','RatRightSclera','RatRightCornea','Baseplate'],2)]:
        manifest=json.loads((root/f'designs/eye-tracker/{sp}/variants/{variant}/{sel}-model.json').read_text())
        source=root/manifest['native_checkpoint']
        assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['native_sha256']
        ref=App.openDocument(str(source))
        doc=App.newDocument(sp.title()+'BodyFit')
        for name in names:
            old=ref.getObject(name)
            if hasattr(old,'Mesh'):
                o=doc.addObject('Mesh::Feature',name)
                m=old.Mesh.copy()
                m.Placement=old.getGlobalPlacement()
                o.Mesh=m
                o.ViewObject.ShapeColor=(.13,.46,.72) if 'Cornea' in name else ((.31,.75,.78) if 'Sclera' in name else (.85,.73,.51))
            else:
                o=doc.addObject('Part::Feature','Baseplate')
                shape=old.Shape.copy()
                shape.Placement=old.getGlobalPlacement()
                o.Shape=shape
                o.ViewObject.ShapeColor=(.62,.35,.76)
        App.closeDocument(ref.Name)
        body=doc.addObject('Mesh::Feature','FittedBody')
        body.Mesh=Mesh.Mesh(str(out/f'{sp}-body.stl'))
        body.Label=inventory[index]['name']+' - adult-length fit'
        body.ViewObject.ShapeColor=(.72,.76,.77)
        doc.recompute()
        T=inventory[index]['fit']['matrix_source_to_checkpoint_mm']
        right=App.Vector(*[t[1] for t in T[:3]])
        up=App.Vector(*[t[2] for t in T[:3]])
        App.setActiveDocument(doc.Name)
        view=Gui.getDocument(doc.Name).activeView()
        view.setCameraOrientation(App.Rotation(right,up,right.cross(up),'ZXY'))
        view.fitAll()
        path=out/f'{sp}-adult-fit.FCStd'
        doc.saveAs(str(path))
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None and 'Document.xml' in archive.namelist()
        App.closeDocument(doc.Name)
        saved=App.openDocument(str(path))
        assert len(saved.Objects)==7 and saved.FittedBody.Mesh.isSolid() and saved.Baseplate.Shape.isValid()
        assert len(saved.Baseplate.Shape.Solids)==1
        App.closeDocument(saved.Name)
        print(path,flush=True)
try:
    build()
except Exception:
    import traceback
    traceback.print_exc()
    finish_isolated(1)
finish_isolated(0)

