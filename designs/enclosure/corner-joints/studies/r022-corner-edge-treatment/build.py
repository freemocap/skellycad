"""Four-tongue corner fit prototype; millimetres, independent screenshot interpretation."""
from pathlib import Path
import json, os, traceback, zipfile
import FreeCAD as A
import FreeCADGui as G
import Part, MeshPart
from PySide import QtWidgets, QtCore
V=A.Vector
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/enclosure/r022-corner-edge-treatment'
OUT.mkdir(parents=True,exist_ok=True)
G.showMainWindow();G.getMainWindow().hide()
app=QtWidgets.QApplication.instance();app.setQuitOnLastWindowClosed(False)

def rounded(w,l,h,p,r):
    s=Part.makeBox(w,l,h,V(*p))
    return s.makeFillet(r,s.Edges)

def tongue(length=17):
    # Local axial direction +Y, exposed face Z=0, insertion depth toward -Z.
    # Narrow neck through 5.26 mouth; wider head behind lips. Pilot is tapped M3.
    neck=rounded(4.8,length,2.3,(-2.4,0,-2.3),.25)
    head=rounded(7,length,2.5,(-3.5,0,-4.5),.35)
    s=neck.fuse(head).removeSplitter()
    # A tapered final 0.8 mm provides a real insertion lead-in beyond edge radii.
    # Four planar cuts remove material only, preserving the seated profile.
    def wedge(points, direction):
        return Part.Face(Part.makePolygon([V(*p) for p in points+[points[0]]])).extrude(V(*direction))
    for sign in (-1,1):
        pts=[(sign*3.5,length-.8,-6),(sign*3.5,length+1,-6),(sign*2.7,length+1,-6),(sign*2.7,length,-6)]
        s=s.cut(wedge(pts,(0,0,8)))
    s=s.cut(wedge([(-5,length-.8,-4.5),(-5,length+1,-4.5),(-5,length+1,-3.7),(-5,length,-3.7)],(10,0,0)))
    s=s.cut(Part.makeCylinder(1.25,7,V(0,length-8,1),V(0,0,-1)))
    # Small pilot-mouth chamfer keeps tapping starts from catching a sharp edge.
    s=s.cut(Part.makeCone(1.5,1.25,.25,V(0,length-8,0),V(0,0,-1)))
    return s.removeSplitter()

def placed(s,rotation,translation):
    t=s.copy();t.Placement=A.Placement(V(*translation),rotation);return t

def feature(d,name,s,color):
    o=d.addObject('PartDesign::Feature',name);o.Shape=s
    o.ViewObject.ShapeColor=color
    return o

def save(d,name):
    d.recompute();path=OUT/(name+'.FCStd');d.saveAs(str(path));A.closeDocument(d.Name)
    with zipfile.ZipFile(path) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
    d=A.openDocument(str(path))
    for o in d.Objects:
        if hasattr(o,'Shape'):assert o.Shape.isValid()
    A.closeDocument(d.Name)

def export(s,name):
    assert s.isValid() and len(s.Solids)==1
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=.025,AngularDeflection=.12,Relative=False)
    assert m.isSolid();m.write(str(OUT/(name+'.stl')))
    s.exportStep(str(OUT/(name+'.step')))
    back=Part.read(str(OUT/(name+'.step')))
    assert back.isValid() and abs(back.Volume-s.Volume)<s.Volume*1e-7

def run():
  try:
    # Plate lies on top of horizontal rails; vertical rail seats on plate at Z=3.
    plate=rounded(20,20,3,(0,0,0),.65)
    t=tongue()
    tongues=[placed(t,A.Rotation(V(0,0,1),-90),(18,10,3)),
             placed(t,A.Rotation(),(10,18,3)),
             placed(t,A.Rotation(V(-1,0,0),V(0,0,1),V(0,1,0),'ZXY'),(10,20,1)),
             placed(t,A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY'),(20,10,1))]
    # Explicit basis: local Y -> world Z; local -Z -> inward -Y or -X.
    s=plate.multiFuse(tongues).removeSplitter()
    # Do not add outward root fillets across the upright seating plane:
    # trial 0.2 mm blends collided with the rail. Preserve the mating shoulders.
    assert s.isValid() and len(s.Solids)==1
    d=A.newDocument('FourTongueCorner')
    obj=feature(d,'PrintableCorner',s,(.92,.59,.20))
    for n,val in [('SlotNeckWidth',4.8),('SlotHeadWidth',7),('InsertionDepth',4.5),('PilotDiameter',2.5),('PlateThickness',3),('ArmProjection',15),('TipLeadIn',.8),('PilotChamfer',.25)]:
        obj.addProperty('App::PropertyLength',n,'Prototype dimensions');setattr(obj,n,val)
    save(d,'four-tongue-corner-r022');export(s,'four-tongue-corner-r022')
    coupon=tongue(18);export(coupon,'slot-fit-coupon-r022')
    # Illustrative rail envelopes with explicit mating slot voids; not exact extrusion CAD.
    rails=[Part.makeBox(65,20,20,V(20,0,-17)),Part.makeBox(20,65,20,V(0,20,-17)),Part.makeBox(20,20,65,V(0,0,3))]
    # Simplified straight slots, independent of tongue solids. Provisional undercut.
    slot=Part.makeBox(5.26,90,1.5,V(-2.63,0,-1.5)).fuse(Part.makeBox(7.32,90,3.5,V(-3.66,0,-5)))
    cuts=[placed(slot,A.Rotation(V(0,0,1),-90),(18,10,3)),placed(slot,A.Rotation(),(10,18,3)),
          placed(slot,A.Rotation(V(-1,0,0),V(0,0,1),V(0,1,0),'ZXY'),(10,20,1)),
          placed(slot,A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY'),(20,10,1))]
    for i,indices in enumerate([(0,),(1,),(2,3)]):
        for j in indices:rails[i]=rails[i].cut(cuts[j])
        assert rails[i].common(s).Volume<1e-5
    insertion_axes=[V(1,0,0),V(0,1,0),V(0,0,1),V(0,0,1)]
    outward=[V(0,0,1),V(0,0,1),V(0,1,0),V(1,0,0)]
    insertion_checks=[]
    for j,rail_index in enumerate([0,1,2,2]):
        for travel in [0,5,15,30]:
            moved=tongues[j].copy();moved.translate(insertion_axes[j]*travel)
            assert moved.common(rails[rail_index]).Volume<1e-5
        lifted=tongues[j].copy();lifted.translate(outward[j]*.5)
        assert lifted.common(rails[rail_index]).Volume<1e-5
        assert lifted.distToShape(rails[rail_index])[0]<1e-6
        insertion_checks.append(dict(tongue=j,axial_samples_mm=[0,5,15,30],lip_contact_lift_mm=.5))
    d=A.newDocument('CornerAssembly')
    feature(d,'PrintableCorner',s,(.92,.59,.20))
    for i,r in enumerate(rails):
        o=feature(d,'RailEnvelope'+str(i),r,(.70,.74,.78));o.ViewObject.Transparency=70
    save(d,'corner-assembly-r022')
    (OUT/'validation.json').write_text(json.dumps(dict(valid=s.isValid(),solids=len(s.Solids),volume_mm3=s.Volume,bounds_mm=[s.BoundBox.XLength,s.BoundBox.YLength,s.BoundBox.ZLength],rail_intersections_mm3=[r.common(s).Volume for r in rails],insertion_checks=insertion_checks,tip_leadin_mm=.8,pilot_chamfer_mm=.25,arm_projection_mm=15,root_blend='outward blend rejected: intersects rail seat',physical_fit='unverified',slot_profile='provisional, coupon required'),indent=2))
    code=0
  except Exception:
    traceback.print_exc();code=1
  finally:
    for name in list(A.listDocuments()):A.closeDocument(name)
    os._exit(code)
QtCore.QTimer.singleShot(0,run);app.exec()


