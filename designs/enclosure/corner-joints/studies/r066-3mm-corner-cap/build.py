"""Rounded external cap for the R011 cube. Millimeters."""
from pathlib import Path
import itertools
import json
import traceback
import zipfile
import FreeCAD as App
import FreeCADGui as Gui
import Part
import MeshPart
V = App.Vector
ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT/"generated/enclosure/r066-3mm-corner-cap"
OUT.mkdir(parents=True,exist_ok=True)
FRAME = OUT.parent/"r011-recessed-corner-cube/clear500-cube-frame-r011.FCStd"


def make_cap():
    vertices = [V(-3,-3,-3),V(75,-3,-3),V(-3,75,-3)]
    outline = Part.makePolygon(vertices+[vertices[0]])
    face = Part.Face(outline).extrude(V(0,0,3))

    # Two bolt axes on each exterior plane, one for each adjoining rail.
    pieces = []
    holes = []
    for angle in (0,120,240):
        rotation = App.Rotation(V(1,1,1),angle)
        part = face.copy()
        part.Placement = App.Placement(V(),rotation)
        pieces.append(part)
        for center in (V(30,10,0),V(10,39,0)):
            holes.append((rotation.multVec(center),rotation.multVec(V(0,0,1))))
    cap = pieces[0].multiFuse(pieces[1:]).removeSplitter()
    cap = cap.common(Part.makeBox(55,55,55,V(-3,-3,-3))).removeSplitter()

    transitions = [e for e in cap.Edges if abs(e.Length-3)<1e-5 and max(e.CenterOfMass)>20]
    cap = cap.makeFillet(3,transitions)
    # Blend the outer shell seams and exposed perimeter, excluding inner contact edges.
    outer = [e for e in cap.Edges if any(
        abs(getattr(e.BoundBox,a+"Min")+3)<1e-6 and
        abs(getattr(e.BoundBox,a+"Max")+3)<1e-6 or abs(getattr(e.BoundBox,a+"Min")-52)<1e-6 and abs(getattr(e.BoundBox,a+"Max")-52)<1e-6 for a in ("X","Y","Z"))]
    cap = cap.makeFillet(1.0,outer)
    for point,direction in holes:
        cap = cap.cut(Part.makeCylinder(2.75,7,point-direction*6,direction))
        cap = cap.cut(Part.makeCylinder(5,0.51,point-direction*3.01,direction))
    assert cap.isValid() and len(cap.Solids)==1
    return cap,holes


def add(doc,name,shape,color):
    obj=doc.addObject("Part::Feature",name)
    obj.Shape=shape
    obj.ViewObject.ShapeColor=color
    return obj


def save_view(doc,name,look):
    doc.recompute()
    view=Gui.activeDocument().activeView()
    view.setCameraOrientation(App.Rotation(V(1,-1,0),V(0,0,1),look,"ZXY"))
    view.fitAll()
    Gui.updateGui()
    path=OUT/(name+".FCStd")
    doc.saveAs(str(path))
    view.saveImage(str(OUT/(name+".png")),1000,800,"White")
    with zipfile.ZipFile(path) as z:
        assert "Document.xml" in z.namelist() and z.testzip() is None


def build():
    cap,holes=make_cap()
    assert all(abs(size-55)<1e-5 for size in (cap.optimalBoundingBox().XLength,cap.optimalBoundingBox().YLength,cap.optimalBoundingBox().ZLength))
    existing=next((d for d in App.listDocuments().values() if d.FileName and Path(d.FileName)==FRAME),None)
    source=existing or App.openDocument(str(FRAME))
    rails=[source.getObject(n).Shape.copy() for n in ("Rail0_10_10","Rail1_10_10","Rail2_10_10")]
    corner=source.getObject("CornerLLL").Shape.copy()
    if existing is None:
        App.closeDocument(source.Name)
    for rail in rails+[corner]:
        assert abs(cap.common(rail).Volume)<1e-6
    registrations=[]
    for p,d in holes:
        matches=[i for i,s in enumerate(rails) if all(getattr(s.BoundBox,a+"Min")-1e-5 <= p[j] <= getattr(s.BoundBox,a+"Max")+1e-5 for j,a in enumerate(("X","Y","Z"))) and s.distToShape(Part.Vertex(p))[0]>2.4]
        assert len(matches)==1
        registrations.append(matches[0])
    assert sorted(registrations)==[0,0,1,1,2,2]
    for gap in (0,.5,1,2,4,8,16,32,64):
        moving=cap.copy()
        moving.translate(V(-gap,-gap,-gap))
        assert all(moving.common(r).Volume<1e-6 for r in rails+[corner])
    cap.exportStep(str(OUT/"corner-cap.step"))
    printable=cap.copy()
    printable.translate(V(3,3,3))
    mesh=MeshPart.meshFromShape(Shape=printable,LinearDeflection=.04,AngularDeflection=.12)
    assert mesh.isSolid()
    mesh.write(str(OUT/"corner-cap.stl"))
    doc=App.newDocument("SixBoltCornerCap")
    add(doc,"Cap",cap,(.2,.65,.77))
    save_view(doc,"corner-cap",V(-1,-1,-.85))
    # Additional inside view reveals the two-sided wraps along each rail.
    view=Gui.activeDocument().activeView()
    view.setCameraOrientation(App.Rotation(V(1,-1,0),V(0,0,1),V(1,1,1),"ZXY"))
    view.fitAll()
    Gui.updateGui()
    view.saveImage(str(OUT/"inside.png"),1000,800,"White")
    App.closeDocument(doc.Name)
    doc=App.newDocument("CornerCapJoint")
    add(doc,"Cap",cap,(.2,.65,.77))
    crop=Part.makeBox(95,95,95,V())
    for i,rail in enumerate(rails):
        add(doc,"Strut"+str(i+1),crop.common(rail),(.72,.75,.78))
    add(doc,"ExistingCornerCube",corner,(.85,.6,.26))
    for i,(p,d) in enumerate(holes):
        shaft=Part.makeCylinder(2.5,8,p-d*2.5,d)
        head=Part.makeCylinder(4.75,2.75,p-d*5.25,d)
        bolt=shaft.fuse(head)
        assert cap.common(bolt).Volume<1e-6
        add(doc,"M5x8Screw"+str(i+1),bolt,(.24,.27,.3))
    save_view(doc,"assembled-corner",V(-1,-1,-.65))
    (OUT/"validation.json").write_text(json.dumps(dict(valid_solid=True,closed_mesh=True,shell_mm=3,overall_mm=55,fasteners_per_rail=[2,2,2],hole_diameter_mm=5.5,seat_mm=2.5,volume_cm3=cap.Volume/1000,rail_clearance_interference_mm3=0),indent=2))


try:
    build()
    (OUT/"error.txt").unlink(missing_ok=True)
except Exception:
    (OUT/"error.txt").write_text(traceback.format_exc())
    raise










