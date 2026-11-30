"""500 mm stock frame and first printed joint trials. Units mm; not fit-qualified."""
from pathlib import Path
import json, hashlib, zipfile, traceback, os
import FreeCAD as App
import FreeCADGui as Gui
import Part, MeshPart
from PySide import QtCore, QtWidgets
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/enclosure/r010-midrail-frame'
OUT.mkdir(parents=True,exist_ok=True)
V=App.Vector
Gui.showMainWindow();Gui.getMainWindow().hide()
app=QtWidgets.QApplication.instance();app.setQuitOnLastWindowClosed(False)

def bracket(rib=4.95,seat=2.5):
    s=Part.makeBox(36,18,6,V(0,-9,0)).fuse(Part.makeBox(6,18,36,V(0,-9,0)))
    for y in (-9,6.5):
        pts=[V(6,y,6),V(36,y,6),V(6,y,36)]
        s=s.fuse(Part.Face(Part.makePolygon(pts+[pts[0]])).extrude(V(0,2.5,0)))
    # Shallow locating ribs; external contact faces are x=0 and z=0.
    s=s.fuse(Part.makeBox(28,rib,.8,V(8,-rib/2,-.8)))
    s=s.fuse(Part.makeBox(.8,rib,28,V(-.8,-rib/2,8)))
    for p,d in ((V(24,0,-1),V(0,0,1)),(V(-1,0,24),V(1,0,0))):
        s=s.cut(Part.makeCylinder(2.75,40,p,d))
    s=s.cut(Part.makeCylinder(5,40,V(24,0,seat)))
    s=s.cut(Part.makeCylinder(5,40,V(seat,0,24),V(1,0,0)))
    return s.removeSplitter()

def top_plate():
    # Flat T plate bridges the coplanar upper slots, with no hanging leg.
    s=Part.makeBox(72,18,6,V(-36,-9,0)).fuse(Part.makeBox(18,46,6,V(-9,0,0)))
    for x,y in ((-24,0),(24,0),(0,34)):
        s=s.cut(Part.makeCylinder(2.75,8,V(x,y,-1)))
        s=s.cut(Part.makeCylinder(5,8,V(x,y,2.5)))
    return s.removeSplitter()

def coupon(rib,seat):
    s=Part.makeBox(30,18,6,V(0,-9,0)).fuse(Part.makeBox(26,rib,.8,V(2,-rib/2,-.8)))
    s=s.cut(Part.makeCylinder(2.75,10,V(15,0,-1)))
    return s.cut(Part.makeCylinder(5,10,V(15,0,seat))).removeSplitter()

def extrusion():
    # Nominal envelope, 5.26 mm slot mouth from supplied 20-2020 drawing.
    # Internal slot contour remains illustrative, not a measured supplier die.
    s=Part.makeBox(20,20,500,V(-10,-10,0))
    cut=Part.makeBox(5.26,3,500,V(-2.63,7,0)).fuse(Part.makeBox(7,3,500,V(-3.5,4,0)))
    for a in (0,90,180,270):
        c=cut.copy();c.rotate(V(),V(0,0,1),a);s=s.cut(c)
    return s.cut(Part.makeCylinder(4.19/2,500))

def add(doc,name,shape,color):
    o=doc.addObject('PartDesign::Feature',name);o.Shape=shape
    o.ViewObject.ShapeColor=color;o.ViewObject.LineColor=(.2,.2,.2)
    assert shape.isValid() and len(shape.Solids)==1 and shape.Volume>0,name
    return o

def save(doc,path,image):
    doc.recompute();doc.saveAs(str(path))
    App.closeDocument(doc.Name);doc=App.openDocument(str(path))
    Gui.activateWorkbench('PartWorkbench');Gui.updateGui()
    Gui.activeDocument().activeView().viewAxonometric();Gui.activeDocument().activeView().fitAll();Gui.updateGui()
    Gui.activeDocument().activeView().saveImage(str(OUT/image),1400,1000,'White')
    doc.save();App.closeDocument(doc.Name)
    with zipfile.ZipFile(path) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
    check=App.openDocument(str(path))
    assert all(o.Shape.isValid() for o in check.Objects if hasattr(o,'Shape'))
    App.closeDocument(check.Name)

def build():
    doc=App.newDocument('Stock500Frame');frame=[];joints=[];beam_axes=[];bolt_points=[]
    groups={n:doc.addObject('App::DocumentObjectGroup',n) for n in ('Frame','PrintedJoints')}
    profile=extrusion();b=bracket()
    def beam(name,p,d):
        s=profile.copy();s.Placement=App.Placement(V(*p),App.Rotation(V(0,0,1),V(*d)))
        o=add(doc,name,s,(.73,.76,.79));groups['Frame'].addObject(o);frame.append(o)
        o.addProperty('App::PropertyLength','CutLength').CutLength=500
        beam_axes.append((name,V(*p),V(*d)))
    def joint(name,p,u,w):
        u,w=V(*u),V(*w);s=b.copy();s.Placement=App.Placement(V(*p),App.Rotation(u,w.cross(u),w,'ZXY'))
        o=add(doc,name,s,(.95,.52,.16));groups['PrintedJoints'].addObject(o);joints.append(o)
        bolt_points.extend((name,s.Placement.multVec(p)) for p in (V(24,0,0),V(0,0,24)))
    for x in (10,530):
        for y in (10,530):beam(f'Post_{x}_{y}',(x,y,0),(0,0,1))
    doc.recompute();doc.saveAs(str(OUT/'midrail-frame-r010.FCStd'))
    for z in (10,250,490):
        inward=1 if z<490 else -1;face=z+10*inward
        for y in (10,530):
            beam(f'RailX_{y}_{z}',(20,y,z),(1,0,0))
            for x,u in ((20,1),(520,-1)):joint(f'JointX_{x}_{y}_{z}',(x,y,face),(u,0,0),(0,0,inward))
        for x in (10,530):
            beam(f'RailY_{x}_{z}',(x,20,z),(0,1,0))
            for y,u in ((20,1),(520,-1)):joint(f'JointY_{x}_{y}_{z}',(x,y,face),(0,u,0),(0,0,inward))
    beam('TopCrossbar',(270,20,490),(0,1,0))
    plate=top_plate()
    for y,angle in ((10,0),(530,180)):
        s=plate.copy();s.Placement=App.Placement(V(270,y,500),App.Rotation(V(0,0,1),angle))
        o=add(doc,f'TopPlate_{y}',s,(.15,.6,.8));groups['PrintedJoints'].addObject(o);joints.append(o)
        bolt_points.extend((o.Name,s.Placement.multVec(p)) for p in (V(-24,0,0),V(24,0,0),V(0,34,0)))
    assert len(frame)==17 and len(joints)==26
    registrations=[]
    for name,p in bolt_points:
        matches=[]
        for member,start,d in beam_axes:
            delta=p-start;t=delta.dot(d);radial=delta-d*t
            # On the centerline of a flat slotted face, away from the cut ends.
            if 6<=t<=494 and abs(radial.Length-10)<1e-6 and sum(abs(v)>1e-6 for v in (radial.x,radial.y,radial.z))==1:
                matches.append(member)
        assert len(matches)==1,(name,p,matches)
        registrations.append(dict(joint=name,point_mm=[p.x,p.y,p.z],member=matches[0]))
    assert len(registrations)==54
    bb=Part.makeCompound([o.Shape for o in frame]).BoundBox
    assert all(abs(a-b)<1e-6 for a,b in zip((bb.XLength,bb.YLength,bb.ZLength),(540,540,500)))
    clashes=[]
    for j in joints:
        contacts=[o.Name for o in frame if j.Shape.distToShape(o.Shape)[0]<1e-6]
        assert len(contacts)==2,(j.Name,contacts)
        for o in frame:
            if j.Shape.common(o.Shape).Volume>1e-5:clashes.append([j.Name,o.Name])
    for i,j in enumerate(joints):
        for k in joints[i+1:]:
            if j.Shape.common(k.Shape).Volume>1e-5:clashes.append([j.Name,k.Name])
    assert not clashes,clashes
    save(doc,OUT/'midrail-frame-r010.FCStd','assembly.png')
    doc=App.newDocument('JointFitTrials');exports=[]
    # Side-down printing: gusset side lies on bed, avoids unsupported internal gusset.
    trials=[('bracket-rib4p95-seat2p5',b),('top-T-plate-seat2p5',plate)]
    # Independent sweeps avoid confounding rib clearance with bolt engagement.
    trials += [(f'coupon-rib{r:g}-seat2p5',coupon(r,2.5)) for r in (4.8,4.95,5.1)]
    trials += [(f'coupon-rib4p95-seat{t:g}',coupon(4.95,t)) for t in (2,3)]
    for i,(name,s) in enumerate(trials):
        s=s.copy()
        if name!='top-T-plate-seat2p5':s.rotate(V(),V(1,0,0),90)
        bb=s.BoundBox;s.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
        mesh=MeshPart.meshFromShape(Shape=s,LinearDeflection=.05,AngularDeflection=.15,Relative=False)
        assert mesh.isSolid() and mesh.CountFacets>0,name
        stl=OUT/(name+'.stl');mesh.write(str(stl))
        exports.append(dict(file=stl.name,sha256=hashlib.sha256(stl.read_bytes()).hexdigest(),solid=True,volume_mm3=s.Volume))
        s.translate(V((i%3)*85,(i//3)*65,0))
        o=add(doc,'Trial'+str(i),s,(.95,.52,.16));o.Label=name
    save(doc,OUT/'joint-fit-trials-r010.FCStd','fit-trials.png')
    report=dict(status='pass',units='mm',frame_members=17,stock_length_mm=500,L_brackets=24,top_plates=2,frame_fasteners=54,midrail_center_above_base_mm=250,bolt_registrations=registrations,
        outside_mm=[540,540,500],clear_mm=[500,500,460],clashes=clashes,
        bracket=dict(legs_mm=36,width_mm=18,wall_mm=6,gusset_mm=2.5,hole_mm=5.5,head_recess_mm=10,seat_mm=2.5,rib_mm=4.95,rib_depth_mm=.8),
        exports=exports,native_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.glob('*.FCStd')},
        zip_and_reopen=True,task_documents_closed=True,
        scope='Geometric validation against nominal illustrative extrusion slots. Actual fit, screw engagement, strength and printer results unverified. Print trial set first.')
    (OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'error.txt').unlink(missing_ok=True)
    print(json.dumps(report),flush=True)

def run():
    code=1
    try:build();code=0
    except Exception:
        (OUT/'error.txt').write_text(traceback.format_exc());traceback.print_exc()
    finally:
        for n in list(App.listDocuments()):App.closeDocument(n)
        os._exit(code)
QtCore.QTimer.singleShot(0,run);app.exec()
