"""R060 seated joint in R010 coordinates. Local Z=0 is the top of both rails."""
from pathlib import Path
import json
import traceback
import zipfile
import FreeCAD as App
import FreeCADGui as Gui
import MeshPart
import Part

V = App.Vector
ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "generated/enclosure/r060-double-t-wrap"
OUT.mkdir(parents=True,exist_ok=True)
GEN = OUT.parent


def shape():
    def flange(z, thickness):
        blank = Part.makeBox(72,26.5,thickness,V(-36,-16.5,z)).fuse(
            Part.makeBox(24,46,thickness,V(-12,0,z))).removeSplitter()
        return blank.makeFillet(4,[e for e in blank.Edges if e.BoundBox.ZLength>thickness-.01])
    top = flange(0,6.8)
    bottom = flange(-24.9,4.5)
    spine = Part.makeBox(72,6.1,20.4,V(-36,-16.5,-20.4))
    spine = spine.makeFillet(4,[e for e in spine.Edges if e.BoundBox.ZLength>20 and e.BoundBox.YMax<-16.49])
    body = top.fuse(spine).fuse(bottom).removeSplitter()
    rims = [e for e in body.Edges if e.BoundBox.ZMin>6.79 or e.BoundBox.ZMax<-24.89]
    body = body.makeFillet(1,rims)
    for x,y in ((-24,0),(24,0),(0,34)):
        body = body.cut(Part.makeCylinder(2.75,10,V(x,y,-1)))
        body = body.cut(Part.makeCylinder(5,7,V(x,y,2.5)))
        body = body.cut(Part.makeCylinder(2.75,6,V(x,y,-25.5)))
        body = body.cut(Part.makeCylinder(5,2,V(x,y,-24.9)))
    assert body.isValid() and len(body.Solids)==1
    return body


def read_shapes(path,names):
    existing = next((d for d in App.listDocuments().values() if d.FileName and Path(d.FileName)==path),None)
    doc = existing or App.openDocument(str(path))
    shapes = [doc.getObject(n).Shape.copy() for n in names]
    if existing is None:
        App.closeDocument(doc.Name)
    return shapes


def add(doc,name,s,color):
    obj=doc.addObject("Part::Feature",name)
    obj.Shape=s
    obj.ViewObject.ShapeColor=color
    return obj


def review(doc,stem,look):
    doc.recompute()
    view=Gui.activeDocument().activeView()
    view.setCameraOrientation(App.Rotation(V(1,0,0),V(0,0,1),look,"ZYX"))
    view.fitAll()
    Gui.updateGui()
    path=OUT/(stem+".FCStd")
    doc.saveAs(str(path))
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None and "Document.xml" in archive.namelist()
    view.saveImage(str(OUT/(stem+".png")),900,660,"White")


def build():
    body=shape()
    old,=read_shapes(GEN/"r059-wraparound-top-t/wraparound-bracket.FCStd",["WraparoundBracket"])
    old.exportStep(str(OUT/"before.step"))
    body.exportStep(str(OUT/"after.step"))
    doc=App.newDocument("WraparoundCrossbarBracket")
    add(doc,"WraparoundBracket",body,(.17,.63,.74))
    review(doc,"wraparound-bracket",V(1,1,.52))
    App.closeDocument(doc.Name)
    # Back spine on the bed, with both flanges growing upward.
    printable=body.copy()
    printable.rotate(V(),V(1,0,0),90)
    printable.translate(V(36,6.8,16.5))
    mesh=MeshPart.meshFromShape(Shape=printable,LinearDeflection=.04,AngularDeflection=.12)
    assert mesh.isSolid()
    mesh.write(str(OUT/"wraparound-bracket.stl"))
    frame=GEN/"r010-midrail-frame/midrail-frame-r010.FCStd"
    cross,near,far=read_shapes(frame,["TopCrossbar","RailX_10_490","RailX_530_490"])
    for y,angle,rail in ((10,0,near),(530,180,far)):
        for distance in range(0,71,2):
            placed=body.copy()
            placed.Placement=App.Placement(V(270,y+(-distance if angle==0 else distance),500),App.Rotation(V(0,0,1),angle))
            assert all(abs(placed.common(s).Volume)<1e-5 for s in (cross,rail))
    doc=App.newDocument("WraparoundCrossbarJoint")
    add(doc,"Bracket",body,(.17,.63,.74))
    crop=Part.makeBox(110,76,30,V(-55,-10,-25))
    for name,s in (("Perimeter",near),("Crossbar",cross)):
        s.translate(V(-270,-10,-500))
        add(doc,name,s.common(crop),(.69,.73,.76))
    review(doc,"assembled-joint",V(1,.9,-.75))
    (OUT/"geometry.json").write_text(json.dumps(dict(baseline_cm3=old.Volume/1000,wrap_cm3=body.Volume/1000,throat_mm=20.4,entry_positions_each_end=36),indent=2))


try:
    build()
except Exception:
    (OUT/"error.txt").write_text(traceback.format_exc())
    raise

