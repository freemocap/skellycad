"""Build the sliding midrail corner and verify it against the R011 frame."""
from pathlib import Path
import json
import traceback
import FreeCAD as App
import FreeCADGui as Gui
import MeshPart
import Part

V = App.Vector
ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "generated/enclosure/r057-rounded-midrail-corner"
FRAME = ROOT / "generated/enclosure/r011-recessed-corner-cube/clear500-cube-frame-r011.FCStd"
HEIGHT = 270
AMBER = (0.95, 0.52, 0.15)
RAIL = (0.68, 0.73, 0.78)


def key_outline(radius, y):
    # A capsule parallel to the rail, centered on its outward-facing slot.
    a, b = 37, 46
    points = [V(a,y,-radius), V(b,y,-radius), V(b,y,radius), V(a,y,radius)]
    return Part.Wire([
        Part.makeLine(points[0],points[1]),
        Part.Arc(points[1],V(b+radius,y,0),points[2]).toShape(),
        Part.makeLine(points[2],points[3]),
        Part.Arc(points[3],V(a-radius,y,0),points[0]).toShape(),
    ])


def wing(post_hole_z):
    # In the XZ plane, fair the raised post pad into a low rounded rail strap.
    def point(x, z):
        return V(x, -15.5, z)
    edges = []
    cursor = point(-15.5, -13)
    def line(x, z):
        nonlocal cursor
        end = point(x, z)
        edges.append(Part.makeLine(cursor, end))
        cursor = end
    def curve(*coords):
        nonlocal cursor
        poles = [cursor] + [point(*pair) for pair in coords]
        spline = Part.BezierCurve()
        spline.setPoles(poles)
        edges.append(spline.toShape())
        cursor = poles[-1]
    line(65, -13)
    line(65, 4)
    curve((65,8), (63,9), (60,9))
    line(37,9)
    curve((22,9), (18,23), (7,23))
    line(-15.5,23)
    line(-15.5,-13)
    strap = Part.Face(Part.Wire(edges)).extrude(V(0,5.5,0))
    # Both the shelf and wall terminate on this same rounded plan outline.
    # The inside heel clears the square post during diagonal side entry.
    def point_xy(x,y):
        return V(x,y,-13)
    a,b,c,d,e,f,g,h = [point_xy(x,y) for x,y in (
        (5.5,-15.5),(61,-15.5),(65,-11.5),(65,0),
        (59,6),(29,6),(25,4.34),(5.5,-15.16))]
    perimeter = Part.Wire([
        Part.makeLine(a,b), Part.Arc(b,point_xy(63.828427,-14.328427),c).toShape(),
        Part.makeLine(c,d), Part.Arc(d,point_xy(63.242641,4.242641),e).toShape(),
        Part.makeLine(e,f), Part.Arc(f,point_xy(26.835,5.569),g).toShape(),
        Part.makeLine(g,h), Part.makeLine(h,a)])
    footprint = Part.Face(perimeter)
    heel = Part.makeBox(35.5,5.5,40,V(-15.5,-15.5,-13))
    strap = strap.common(footprint.extrude(V(0,0,40)).fuse(heel))
    shelf = footprint.extrude(V(0,0,3))
    key = Part.Face(key_outline(2.15,-10)).extrude(V(0,0.35,0))
    lead = Part.makeLoft([key_outline(2.15,-9.65),key_outline(1.15,-8.7)],True,True)
    wall_rib = key.fuse(lead)
    paddle_rib = wall_rib.copy()
    paddle_rib.rotate(V(), V(1,0,0), 90)
    strap = strap.fuse(shelf).fuse(wall_rib).fuse(paddle_rib)
    for x,z in ((0,post_hole_z),(29,0),(54,0)):
        axis = V(0,1,0)
        strap = strap.cut(Part.makeCylinder(2.75,7,V(x,-16,z),axis))
        strap = strap.cut(Part.makeCylinder(5,2.5,V(x,-15.5,z),axis))
    return strap


def feature(doc,name,shape,color):
    obj = doc.addObject("Part::Feature",name)
    obj.Shape = shape
    obj.ViewObject.ShapeColor = color
    obj.ViewObject.LineColor = (0.15,0.18,0.20)
    return obj


def snapshot(doc,name):
    doc.recompute()
    view = Gui.activeDocument().activeView()
    if name == "bracket.png":
        view.setCameraOrientation(App.Rotation(V(1,-1,0),V(0,0,1),V(-1,-1,0.52),"ZXY"))
    else:
        view.viewAxonometric()
    view.fitAll()
    Gui.updateGui()
    view.saveImage(str(OUT/name),1000,800,"White")


def build():
    left = wing(13)
    right = wing(-4).mirror(V(), V(1,-1,0))
    bracket = left.fuse(right).removeSplitter()
    # Select the two exterior rim chains and their shared vertical spine.
    rim = []
    for edge in bracket.Edges:
        box = edge.BoundBox
        exterior = box.XMax < -15.499 or box.YMax < -15.499
        spine = box.XMax < -15.499 and box.YMax < -15.499
        if exterior and (spine or box.ZMin > 8.9 or box.ZMax < -12.99):
            rim.append(edge)
    assert len(rim) == 11
    bracket = bracket.makeFillet(1.5,rim).removeSplitter()
    assert bracket.isValid() and len(bracket.Solids) == 1
    printable = bracket.copy()
    printable.translate(V(15.5,15.5,13))
    mesh = MeshPart.meshFromShape(Shape=printable,LinearDeflection=0.04,AngularDeflection=0.15)
    assert mesh.isSolid()
    mesh.write(str(OUT/"sliding-corner.stl"))
    doc = App.newDocument("SlidingMidrailCorner")
    feature(doc,"SlidingCorner",bracket,AMBER)
    snapshot(doc,"bracket.png")
    doc.saveAs(str(OUT/"sliding-corner.FCStd"))
    App.closeDocument(doc.Name)

    existing = next((d for d in App.listDocuments().values() if d.FileName and Path(d.FileName)==FRAME),None)
    source = existing or App.openDocument(str(FRAME))
    frame = [(o.Name,o.Shape.copy()) for o in source.Objects if hasattr(o,"Shape") and o.Shape.Solids and (o.Name.startswith("Rail") or o.Name.startswith("Corner"))]
    if existing is None:
        App.closeDocument(source.Name)
    assert len(frame)==20, [n for n,s in frame]
    doc = App.newDocument("AdjustableMidrail")
    for name,shape in frame:
        feature(doc,name,shape,RAIL if name.startswith("Rail") else AMBER)
    middle = []
    for name,shape in frame:
        if name.startswith(("Rail0_","Rail1_")) and name.endswith("_10"):
            rail = shape.copy()
            rail.translate(V(0,0,HEIGHT-10))
            middle.append(rail)
            feature(doc,"Mid"+name,rail,(0.43,0.61,0.71))
    assert len(middle)==4
    collisions = []
    for i,(x,y) in enumerate(((10,10),(530,10),(530,530),(10,530))):
        copy = bracket.copy()
        copy.rotate(V(),V(0,0,1),90*i)
        copy.translate(V(x,y,HEIGHT))
        feature(doc,"SlidingCorner"+str(i+1),copy,AMBER)
        for solid in middle+[s for n,s in frame]:
            if copy.BoundBox.intersect(solid.BoundBox):
                collisions.append(abs(copy.common(solid).Volume))
    assert max(collisions)<1e-5, collisions
    # Test the approach from 1.5 mm below the final shelf elevation against the actual three rail profiles.
    insertion = []
    offsets = list(range(75,1,-1)) + [n/20 for n in range(39,-1,-1)]
    for offset in offsets:
        moving = bracket.copy()
        moving.translate(V(10-offset,10-offset,HEIGHT-min(offset,1.5)))
        for rail in middle+[s for n,s in frame if n.startswith("Rail2")]:
            if moving.BoundBox.intersect(rail.BoundBox):
                insertion.append(abs(moving.common(rail).Volume))
    assert max(insertion)<1e-5, max(insertion)
    snapshot(doc,"assembly.png")
    doc.saveAs(str(OUT/"adjustable-midrail.FCStd"))
    App.closeDocument(doc.Name)
    # Short cropped copies of the assembled rails show the outside bolt seats.
    doc = App.newDocument("MidrailDetail")
    crop = Part.makeBox(112,112,104,V(-12,-12,HEIGHT-52))
    corner = bracket.copy()
    corner.translate(V(10,10,HEIGHT))
    feature(doc,"CornerDetail",corner,AMBER)
    for i,rail in enumerate(middle+[s for n,s in frame if n.startswith("Rail2")]):
        segment = crop.common(rail)
        if segment.Volume>0.01:
            feature(doc,"Reference"+str(i),segment,RAIL)
    doc.recompute()
    view = Gui.activeDocument().activeView()
    view.setCameraOrientation(App.Rotation(V(1,-1,0),V(1,1,3),V(-1,-1,0.9),"ZXY"))
    view.fitAll()
    Gui.updateGui()
    view.saveImage(str(OUT/"joint.png"),960,768,"White")
    doc.saveAs(str(OUT/"corner-detail.FCStd"))
    App.closeDocument(doc.Name)
    (OUT/"validation.json").write_text(json.dumps(dict(volume_cm3=bracket.Volume/1000,mesh_closed=mesh.isSolid(),side_entry_samples=len(offsets),maximum_entry_interference_mm3=max(insertion),maximum_interference_mm3=max(collisions),horizontal_rail_count=len(middle),layer_center_mm=HEIGHT),indent=2))


OUT.mkdir(parents=True,exist_ok=True)
try:
    build()
except Exception:
    (OUT/"error.txt").write_text(traceback.format_exc())
    raise





