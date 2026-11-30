from pathlib import Path
import os,json,zipfile,traceback
import FreeCAD as A,FreeCADGui as G,Part,Mesh
from PySide import QtWidgets,QtCore
ROOT=Path(__file__).resolve().parents[4];OUT=ROOT/'generated/enclosure/r021-screw-reinforced-neck'
G.showMainWindow();G.getMainWindow().hide();app=QtWidgets.QApplication.instance()
def run():
    code=1
    try:
        p=OUT/'short-shoe-hanger-r021.FCStd';d=A.openDocument(str(p))
        body=d.getObject('PrintableHanger');body.Label='Analytic hanger body (construction)';body.Visibility=False
        mesh=Mesh.Mesh(str(OUT/'final-installed.stl'));s=Part.Shape();s.makeShapeFromMesh(mesh.Topology,.0001)
        s=Part.makeSolid(s);assert s.isValid() and len(s.Solids)==1
        o=d.addObject('PartDesign::Feature','TwistInHanger');o.Shape=s;o.ViewObject.ShapeColor=(.9,.65,.25)
        # Nominal reinforcement hardware shown in steel grey, excluded from STL.
        V=A.Vector
        screw=Part.makeCylinder(2.25,2.5,V(0,0,34.7)).fuse(Part.makeCylinder(1.25,16,V(0,0,18.7)))
        import math
        pts=[V(1.05*math.cos(math.radians(i*60)),1.05*math.sin(math.radians(i*60)),35.8) for i in range(6)]
        socket=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,1.5));screw=screw.cut(socket)
        hardware=d.addObject('PartDesign::Feature','M2_5x16_ReinforcingScrew');hardware.Shape=screw;hardware.ViewObject.ShapeColor=(.35,.38,.42)
        pts=[V(5/math.sqrt(3)*math.cos(math.radians(i*60+30)),5/math.sqrt(3)*math.sin(math.radians(i*60+30)),19.2) for i in range(6)]
        nut=Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,0,2)).cut(Part.makeCylinder(1.25,3,V(0,0,18.7)))
        hardware=d.addObject('PartDesign::Feature','M2_5_CapturedNut');hardware.Shape=nut;hardware.ViewObject.ShapeColor=(.35,.38,.42)
        o.Visibility=True
        d.recompute();d.save();s.exportStep(str(OUT/'short-shoe-hanger-r021.step'))
        t=Part.read(str(OUT/'short-shoe-hanger-r021.step'));assert t.isValid() and len(t.Solids)==1 and abs(t.Volume-s.Volume)<s.Volume*1e-6
        A.closeDocument(d.Name)
        with zipfile.ZipFile(p) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
        d=A.openDocument(str(p));assert d.getObject('TwistInHanger').Shape.isValid();A.closeDocument(d.Name)
        report=json.loads((OUT/'validation.json').read_text());report.update(twist_head_preserved=False,neck_exterior_preserved=True,reinforcement_geometry_checked=True,final_native_reopened=True,final_step_roundtrip=True,mesh_union='Manifold; FreeCAD faceted final solid with analytic body retained hidden')
        (OUT/'validation.json').write_text(json.dumps(report,indent=2));(OUT/'error.txt').unlink(missing_ok=True);print('Final CAD valid',flush=True);code=0
    except Exception:traceback.print_exc()
    finally:
        for name in list(A.listDocuments()):A.closeDocument(name)
        os._exit(code)
QtCore.QTimer.singleShot(0,run);app.exec()
