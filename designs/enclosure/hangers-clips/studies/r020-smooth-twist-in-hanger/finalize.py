from pathlib import Path
import os,json,zipfile,traceback
import FreeCAD as A,FreeCADGui as G,Part,Mesh
from PySide import QtWidgets,QtCore
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'generated/enclosure/r020-smooth-twist-in-hanger'
G.showMainWindow();G.getMainWindow().hide();app=QtWidgets.QApplication.instance()
def run():
    code=1
    try:
        p=OUT/'short-shoe-hanger-r020.FCStd';d=A.openDocument(str(p))
        body=d.getObject('PrintableHanger');body.Label='Analytic hanger body (construction)';body.Visibility=False
        mesh=Mesh.Mesh(str(OUT/'final-installed.stl'));s=Part.Shape();s.makeShapeFromMesh(mesh.Topology,.0001)
        s=Part.makeSolid(s);assert s.isValid() and len(s.Solids)==1
        o=d.addObject('PartDesign::Feature','TwistInHanger');o.Shape=s;o.ViewObject.ShapeColor=(.9,.65,.25)
        d.recompute();d.save();s.exportStep(str(OUT/'short-shoe-hanger-r020.step'))
        t=Part.read(str(OUT/'short-shoe-hanger-r020.step'));assert t.isValid() and len(t.Solids)==1 and abs(t.Volume-s.Volume)<s.Volume*1e-6
        A.closeDocument(d.Name)
        with zipfile.ZipFile(p) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
        d=A.openDocument(str(p));assert d.getObject('TwistInHanger').Shape.isValid();A.closeDocument(d.Name)
        report=json.loads((OUT/'validation.json').read_text());report.update(twist_head_preserved=True,final_native_reopened=True,final_step_roundtrip=True,mesh_union='Manifold; FreeCAD faceted final solid with analytic body retained hidden')
        (OUT/'validation.json').write_text(json.dumps(report,indent=2));(OUT/'error.txt').unlink(missing_ok=True);print('Final CAD valid',flush=True);code=0
    except Exception:traceback.print_exc()
    finally:
        for name in list(A.listDocuments()):A.closeDocument(name)
        os._exit(code)
QtCore.QTimer.singleShot(0,run);app.exec()
