"""Simple recessed three-way cube; mm. Independent design, no supplied mesh edits."""
from pathlib import Path
import itertools,json,hashlib,zipfile,os,traceback
import FreeCAD as App
import FreeCADGui as Gui
import Part,MeshPart
from PySide import QtWidgets,QtCore
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/enclosure/r011-recessed-corner-cube'
OUT.mkdir(parents=True,exist_ok=True)
V=App.Vector
RECESS=.6
SEAT=2.0
AXES=[V(1,0,0),V(0,1,0),V(0,0,1)]
Gui.showMainWindow();Gui.getMainWindow().hide()
app=QtWidgets.QApplication.instance();app.setQuitOnLastWindowClosed(False)

def cube():
    s=Part.makeBox(20-RECESS,20-RECESS,20-RECESS,V(RECESS,RECESS,RECESS))
    for d in AXES:
        start=V(10,10,10)-d*11
        s=s.cut(Part.makeCylinder(2.75,22,start,d))
        # Seat lies at coordinate18; mating face at20; head enters from outside.
        s=s.cut(Part.makeCylinder(5,19,start,d))
    return s.removeSplitter()

def add(doc,name,s,color):
    assert s.isValid() and len(s.Solids)==1 and s.Volume>0,name
    o=doc.addObject('PartDesign::Feature',name);o.Shape=s;o.ViewObject.ShapeColor=color
    return o

def finish(doc,path,png):
    doc.recompute();doc.saveAs(str(path));App.closeDocument(doc.Name)
    doc=App.openDocument(str(path));Gui.activateWorkbench('PartWorkbench');Gui.updateGui()
    view=Gui.activeDocument().activeView()
    # View toward outside corner to expose the three head-access pockets.
    rot=App.Rotation(V(),V(0,0,1),V(-1,-1,.7),'ZYX')
    view.setCameraOrientation(rot.Q);view.fitAll();Gui.updateGui()
    view.saveImage(str(OUT/png),1400,1000,'White');doc.save();App.closeDocument(doc.Name)
    with zipfile.ZipFile(path) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
    check=App.openDocument(str(path))
    assert all(o.Shape.isValid() for o in check.Objects if hasattr(o,'Shape'))
    App.closeDocument(check.Name)

def extrusion():
    s=Part.makeBox(20,20,500,V(-10,-10,0))
    slot=Part.makeBox(5.26,3,500,V(-2.63,7,0)).fuse(Part.makeBox(7,3,500,V(-3.5,4,0)))
    for angle in (0,90,180,270):
        cut=slot.copy();cut.rotate(V(),V(0,0,1),angle);s=s.cut(cut)
    # Tapped bore represented by nominal M5 major diameter; no helical threads.
    return s.cut(Part.makeCylinder(2.5,500))

def build():
    s=cube();heads=[];bolts=[]
    for d in AXES:
        bearing=V(10,10,10)+d*8
        head=Part.makeCylinder(9.5/2,2.75,bearing-d*2.75,d)
        bolt=head.fuse(Part.makeCylinder(2.5,8,bearing,d))
        assert s.common(bolt).Volume<1e-6
        heads.append(head);bolts.append(bolt)
    head_clearances=[a.distToShape(b)[0] for a,b in itertools.combinations(heads,2)]
    assert min(head_clearances)>.1,head_clearances
    # Straight tool and screw insertion corridors are clear with other bolts installed.
    for i,d in enumerate(AXES):
        tool=Part.makeCylinder(1.75,17,V(10,10,10)-d*11,d)
        entry=Part.makeCylinder(9.5/2,16.25,V(10,10,10)-d*11,d)
        assert s.common(tool).Volume<1e-6 and s.common(entry).Volume<1e-6
        assert all(entry.common(b).Volume<1e-6 for j,b in enumerate(bolts) if i!=j)
    doc=App.newDocument('RecessedCornerCube')
    part=add(doc,'CornerCube',s,(.95,.5,.15))
    for name,value in (('OutsideRecess',RECESS),('BoltSeatThickness',SEAT),('ClearanceHoleDiameter',5.5),('HeadPocketDiameter',10.0)):
        part.addProperty('App::PropertyLength',name,'Dimensions');setattr(part,name,value)
    for i,b in enumerate(bolts):
        o=add(doc,f'BoltEnvelope_{i}',b,(.3,.3,.3));o.Visibility=False
    finish(doc,OUT/'recessed-corner-cube-r011.FCStd','corner-cube.png')
    printshape=s.copy();printshape.translate(V(-RECESS,-RECESS,-RECESS))
    mesh=MeshPart.meshFromShape(Shape=printshape,LinearDeflection=.025,AngularDeflection=.12,Relative=False)
    assert mesh.isSolid();mesh.write(str(OUT/'recessed-corner-cube-r011.stl'))
    step_path=OUT/'recessed-corner-cube-r011.step'
    printshape.exportStep(str(step_path))
    step_check=Part.read(str(step_path))
    assert step_check.isValid() and len(step_check.Solids)==1 and abs(step_check.Volume-printshape.Volume)<printshape.Volume*1e-7
    doc=App.newDocument('Clear500Cube');members=[];corners=[];profile=extrusion()
    for axis in range(3):
        other=[i for i in range(3) if i!=axis]
        for a,b in itertools.product((10,530),repeat=2):
            p=[0.,0.,0.];p[axis]=20;p[other[0]]=a;p[other[1]]=b
            shape=profile.copy();shape.Placement=App.Placement(V(*p),App.Rotation(V(0,0,1),AXES[axis]))
            o=add(doc,f'Rail{axis}_{a}_{b}',shape,(.73,.76,.79));members.append(o)
            o.addProperty('App::PropertyLength','CutLength').CutLength=500
    doc.recompute();doc.saveAs(str(OUT/'clear500-cube-frame-r011.FCStd'))
    for signs in itertools.product((1,-1),repeat=3):
        m=App.Matrix();m.A11,m.A22,m.A33=signs
        m.A14,m.A24,m.A34=[0 if a==1 else 540 for a in signs]
        c=s.transformGeometry(m)
        o=add(doc,'Corner'+''.join('L' if a==1 else 'H' for a in signs),c,(.95,.5,.15));corners.append(o)
        contacts=[r for r in members if c.distToShape(r.Shape)[0]<1e-6]
        assert len(contacts)==3
        assert all(c.common(r.Shape).Volume<1e-5 for r in members)
    volume=Part.makeBox(500,500,500,V(20,20,20))
    assert all(o.Shape.common(volume).Volume<1e-5 for o in members+corners)
    assert len(members)==12 and len(corners)==8
    railbb=Part.makeCompound([o.Shape for o in members]).BoundBox
    assert all(abs(a-540)<1e-6 for a in (railbb.XLength,railbb.YLength,railbb.ZLength))
    assert abs(min(o.Shape.BoundBox.ZMin for o in members))<1e-6
    assert abs(min(o.Shape.BoundBox.ZMin for o in corners)-RECESS)<1e-6
    finish(doc,OUT/'clear500-cube-frame-r011.FCStd','frame.png')
    report=dict(status='pass',units='mm',connector_bounds_mm=[19.4]*3,outside_face_recess_mm=RECESS,
        mating_face_coordinates_mm=[20]*3,rail_centerline_coordinates_mm=[10]*3,
        clear_volume_mm=[500]*3,outside_frame_mm=[540]*3,rail_count=12,rail_length_mm=500,cube_count=8,
        screw='M5 x 8 ISO7380-style button-head envelope; measured supplied screw still needs checking',
        nominal_end_engagement_mm=6,seat_mm=SEAT,head_pair_clearances_mm=head_clearances,
        bolt_and_tool_clearance=True,connector_frame_collisions=False,zip_reopen_valid=True,task_documents_closed=True,
        scope='Geometric prototype only: M5-tapped rail ends required; physical fit, print strength, seating and racking unverified.',
        sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in OUT.iterdir() if p.suffix in ('.FCStd','.stl','.step')})
    (OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    (OUT/'error.txt').unlink(missing_ok=True);print(json.dumps(report),flush=True)

def run():
    status=1
    try:build();status=0
    except Exception:
        (OUT/'error.txt').write_text(traceback.format_exc());traceback.print_exc()
    finally:
        for name in list(App.listDocuments()):App.closeDocument(name)
        os._exit(status)
QtCore.QTimer.singleShot(0,run);app.exec()
