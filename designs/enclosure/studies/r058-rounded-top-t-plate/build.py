from pathlib import Path
import traceback
import zipfile
import FreeCAD as App
import FreeCADGui as Gui
import Part
import MeshPart

V = App.Vector
ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "generated/enclosure/r058-rounded-top-t-plate"
BASE = ROOT / "generated/enclosure/r010-midrail-frame/midrail-frame-r010.FCStd"
OUT.mkdir(parents=True, exist_ok=True)


def build():
    height = 5.0
    plate = Part.makeBox(72,18,height,V(-36,-9,0)).fuse(
        Part.makeBox(18,46,height,V(-9,0,0))).removeSplitter()
    corners = [e for e in plate.Edges if e.BoundBox.ZLength > height-0.01]
    assert len(corners) == 8
    plate = plate.makeFillet(5.0,corners)
    rim = [e for e in plate.Edges if e.BoundBox.ZMin > height-0.01]
    plate = plate.makeFillet(0.8,rim)
    centers = [(-24,0),(24,0),(0,34)]
    for x,y in centers:
        plate = plate.cut(Part.makeCylinder(2.75,height+2,V(x,y,-1)))
        plate = plate.cut(Part.makeCylinder(5,height,V(x,y,2.5)))
    assert plate.isValid() and len(plate.Solids)==1
    existing = next((d for d in App.listDocuments().values() if d.FileName and Path(d.FileName)==BASE),None)
    frame = existing or App.openDocument(str(BASE))
    for y,angle in ((10,0),(530,180)):
        placed = plate.copy()
        placed.Placement = App.Placement(V(270,y,500),App.Rotation(V(0,0,1),angle))
        rails = [frame.getObject(f"RailX_{y}_490").Shape,frame.TopCrossbar.Shape]
        for rail in rails:
            assert placed.distToShape(rail)[0] < 1e-6 and placed.common(rail).Volume < 1e-6
        for center,rail in zip(centers,[rails[0],rails[0],rails[1]]):
            slot = placed.Placement.multVec(V(*center,0))
            assert rail.distToShape(Part.Vertex(slot))[0] > 2.4
            assert rail.BoundBox.isInside(slot)
    if existing is None:
        App.closeDocument(frame.Name)
    doc = App.newDocument("RoundedTopTPlate")
    obj = doc.addObject("Part::Feature","Plate")
    obj.Label = "Rounded crossbar T-plate (5 mm)"
    obj.Shape = plate
    obj.ViewObject.ShapeColor = (0.19,0.63,0.76)
    doc.recompute()
    view = Gui.activeDocument().activeView()
    view.setCameraOrientation(App.Rotation(V(1,0,0),23))
    view.fitAll()
    Gui.updateGui()
    path = OUT / "rounded-top-t-plate.FCStd"
    doc.saveAs(str(path))
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None and "Document.xml" in archive.namelist()
    mesh = MeshPart.meshFromShape(Shape=plate,LinearDeflection=.025,AngularDeflection=.12)
    assert mesh.isSolid()
    mesh.write(str(OUT/"rounded-top-t-plate.stl"))
    view.saveImage(str(OUT/"plate.png"),900,660,"White")


try:
    build()
except Exception:
    (OUT/"error.txt").write_text(traceback.format_exc())
    raise
