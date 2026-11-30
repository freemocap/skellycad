"""Four-tongue corner fit prototype; millimetres, independent screenshot interpretation."""
from pathlib import Path
import json, os, traceback, zipfile
import FreeCAD as A
import FreeCADGui as G
import Part, MeshPart
from PySide import QtWidgets, QtCore
V=A.Vector
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/enclosure/r024-accessible-corner'
OUT.mkdir(parents=True,exist_ok=True)
G.showMainWindow();G.getMainWindow().hide()
app=QtWidgets.QApplication.instance();app.setQuitOnLastWindowClosed(False)

def rounded(w,l,h,p,r):
    s=Part.makeBox(w,l,h,V(*p))
    return s.makeFillet(r,s.Edges)

def tongue(length=32):
    # Local axial direction +Y, exposed face Z=0, insertion depth toward -Z.
    # Narrow neck through 5.26 mouth; wider head behind lips. Pilot is tapped M3.
    neck=rounded(4.8,length,2.3,(-2.4,0,-2.3),.25)
    head=rounded(7,length,2.5,(-3.5,0,-4.5),.35)
    s=neck.fuse(head).removeSplitter()
    # Smooth ellipsoidal nose: 4 mm axial guide, narrows in width and depth.
    matrix=A.Matrix();matrix.A11=5;matrix.A22=4;matrix.A33=3.5
    nose=Part.makeSphere(1).transformGeometry(matrix)
    nose.translate(V(0,length-4,-2.25))
    envelope=Part.makeBox(12,length-4,10,V(-6,0,-7)).fuse(nose)
    s=s.common(envelope).removeSplitter()
    s=s.cut(Part.makeCylinder(1.25,7,V(0,26,1),V(0,0,-1)))
    # Small pilot-mouth chamfer keeps tapping starts from catching a sharp edge.
    s=s.cut(Part.makeCone(1.5,1.25,.25,V(0,26,0),V(0,0,-1)))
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
    print('STEP',back.isValid(),abs(back.Volume-s.Volume)/s.Volume,flush=True)
    assert back.isValid() and abs(back.Volume-s.Volume)<s.Volume*1e-5

def run():
  try:
    # Plate lies on top of horizontal rails; vertical rail seats on plate at Z=3.
    # Cap underside meets the horizontal tongue underside at Z=-1.5.
    plate=rounded(20,20,4.5,(0,0,-1.5),.65)
    t=tongue()
    tongues=[placed(t,A.Rotation(V(0,0,1),-90),(18,10,3)),
             placed(t,A.Rotation(),(10,18,3)),
             placed(t,A.Rotation(V(-1,0,0),V(0,0,1),V(0,1,0),'ZXY'),(10,20,1)),
             placed(t,A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY'),(20,10,1))]
    # Explicit basis: local Y -> world Z; local -Z -> inward -Y or -X.
    s=plate.multiFuse(tongues).removeSplitter()
    # All exported geometry has its common bottom plane at Z=0.
    s.translate(V(0,0,1.5))
    for t in tongues:t.translate(V(0,0,1.5))
    below=Part.makeBox(100,100,20,V(-30,-30,-20.00001))
    assert s.common(below).Volume<1e-8
    bottom_area=sum(f.Area for f in s.Faces if f.BoundBox.ZLength<1e-7 and abs(f.CenterOfMass.z)<1e-7)
    assert bottom_area>300
    assert all(t.common(below).Volume<1e-8 for t in tongues[:2])
    # Do not add outward root fillets across the upright seating plane:
    # trial 0.2 mm blends collided with the rail. Preserve the mating shoulders.
    assert s.isValid() and len(s.Solids)==1
    d=A.newDocument('FourTongueCorner')
    obj=feature(d,'PrintableCorner',s,(.92,.59,.20))
    for n,val in [('SlotNeckWidth',4.8),('SlotHeadWidth',7),('InsertionDepth',4.5),('PilotDiameter',2.5),('PlateThickness',4.5),('ArmProjection',30),('ScrewCentreFromSeat',24),('TipLeadIn',4),('PilotChamfer',.25)]:
        obj.addProperty('App::PropertyLength',n,'Prototype dimensions');setattr(obj,n,val)
    save(d,'four-tongue-corner-r024');export(s,'four-tongue-corner-r024')
    coupon=tongue();coupon.translate(V(0,0,4.5));export(coupon,'slot-fit-coupon-r024')
    # Illustrative rail envelopes with explicit mating slot voids; not exact extrusion CAD.
    rails=[Part.makeBox(65,20,20,V(20,0,-17)),Part.makeBox(20,65,20,V(0,20,-17)),Part.makeBox(20,20,65,V(0,0,3))]
    # Simplified straight slots, independent of tongue solids. Provisional undercut.
    slot=Part.makeBox(5.26,90,1.5,V(-2.63,0,-1.5)).fuse(Part.makeBox(7.32,90,3.5,V(-3.66,0,-5)))
    cuts=[placed(slot,A.Rotation(V(0,0,1),-90),(18,10,3)),placed(slot,A.Rotation(),(10,18,3)),
          placed(slot,A.Rotation(V(-1,0,0),V(0,0,1),V(0,1,0),'ZXY'),(10,20,1)),
          placed(slot,A.Rotation(V(0,1,0),V(0,0,1),V(1,0,0),'ZXY'),(20,10,1))]
    for r in rails:r.translate(V(0,0,1.5))
    for c in cuts:c.translate(V(0,0,1.5))
    for i,indices in enumerate([(0,),(1,),(2,3)]):
        for j in indices:rails[i]=rails[i].cut(cuts[j])
        assert rails[i].common(s).Volume<1e-5
    insertion_axes=[V(1,0,0),V(0,1,0),V(0,0,1),V(0,0,1)]
    outward=[V(0,0,1),V(0,0,1),V(0,1,0),V(1,0,0)]
    insertion_checks=[]
    screw_centres=[V(44,10,4.5),V(10,44,4.5),V(10,20,28.5),V(20,10,28.5)]
    # A 4 mm diameter straight tool, outside the entry face, clears the assembled
    # simplified rails and a conservative 20 mm adjacent-rail obstruction zone.
    tools=[Part.makeCylinder(2,30,c+n*.3,n) for c,n in zip(screw_centres,outward)]
    blockers=[Part.makeBox(20,20,30,V(20,0,4.5)),Part.makeBox(20,20,30,V(0,20,4.5)),
              Part.makeBox(20,30,20,V(0,20,4.5)),Part.makeBox(30,20,20,V(20,0,4.5))]
    access_clearances=[]
    for tool,blocker in zip(tools,blockers):
        assert tool.common(s).Volume<1e-5
        assert all(tool.common(r).Volume<1e-5 for r in rails)
        clearance=tool.distToShape(blocker)[0]
        assert clearance>=2-1e-6
        access_clearances.append(clearance)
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
    for i,tool in enumerate(tools):
        o=feature(d,'HexKeyAccess'+str(i),tool,(.2,.65,.3));o.Visibility=False
    save(d,'corner-assembly-r024')
    (OUT/'validation.json').write_text(json.dumps(dict(valid=s.isValid(),solids=len(s.Solids),volume_mm3=s.Volume,bounds_mm=[s.BoundBox.XLength,s.BoundBox.YLength,s.BoundBox.ZLength],rail_intersections_mm3=[r.common(s).Volume for r in rails],insertion_checks=insertion_checks,tool_diameter_mm=4,tool_obstruction_clearances_mm=access_clearances,tip_leadin_mm=4,pilot_chamfer_mm=.25,arm_projection_mm=30,screw_centre_from_seat_mm=24,flat_bottom_area_mm2=bottom_area,bottom_plane_mm=0,root_blend='outward blend rejected: intersects rail seat',physical_fit='unverified',slot_profile='provisional, coupon required'),indent=2))
    code=0
  except Exception:
    traceback.print_exc();code=1
  finally:
    for name in list(A.listDocuments()):A.closeDocument(name)
    os._exit(code)
QtCore.QTimer.singleShot(0,run);app.exec()







