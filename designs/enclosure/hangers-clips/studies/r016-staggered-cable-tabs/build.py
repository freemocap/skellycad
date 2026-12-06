"""Short downward female cold-shoe hanger. All dimensions mm; fit prototype."""
from pathlib import Path
import json, os, traceback, zipfile
import FreeCAD as App
import FreeCADGui as Gui
import Part, MeshPart
from PySide import QtWidgets, QtCore
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/enclosure/r016-staggered-cable-tabs'
OUT.mkdir(parents=True,exist_ok=True)
V=App.Vector
# Receiver adapted with print clearance from [@smallrigColdShoeR012].
CHANNEL=19.0
THROAT=13.5
LIP=1.5
GAP=2.4
DROP=30.0
TOP=LIP+DROP
PLATE=3.5
Gui.showMainWindow();Gui.getMainWindow().hide()
app=QtWidgets.QApplication.instance();app.setQuitOnLastWindowClosed(False)
def box(x,y,z,p):return Part.makeBox(x,y,z,V(*p))
def rounded_box(x,y,z,p,r):
    shape=box(x,y,z,p)
    edges=[e for e in shape.Edges if e.BoundBox.ZLength>z-.01]
    return shape.makeFillet(r,edges)
def add(doc,name,shape,color):
    assert shape.isValid() and len(shape.Solids)==1 and shape.Volume>0,name
    o=doc.addObject('PartDesign::Feature',name);o.Shape=shape;o.ViewObject.ShapeColor=color
    return o
def build():
    receiver=rounded_box(27,30,7.9,(-13.5,-15,0),2.5)
    receiver=receiver.makeFillet(.7,[e for e in receiver.Edges if e.BoundBox.ZLength<.01])
    receiver=receiver.cut(box(CHANNEL,26,GAP,(-CHANNEL/2,-16,LIP)))
    receiver=receiver.cut(box(THROAT,26,LIP+.1,(-THROAT/2,-16,-.1)))
    # Removable M3 cross-bolt blocks the open end after inserting the shoe.
    pin_axis=V(1,0,0)
    receiver=receiver.cut(Part.makeCylinder(1.65,29,V(-14.5,-12,2.7),pin_axis))
    stem=rounded_box(12,16,TOP-PLATE-7.8,(-6,-8,7.8),4)
    plate=rounded_box(60,20,PLATE,(-30,-10,TOP-PLATE),7)
    plate=plate.makeFillet(.6,[e for e in plate.Edges if e.BoundBox.ZLength<.01])
    key=box(10,4.8,1.2,(-5,-2.4,TOP))
    s=receiver.fuse(stem).fuse(plate).removeSplitter()
    # Blend the stem into both plates, away from shoe and screw interfaces.
    junctions=[e for e in s.Edges if e.BoundBox.ZLength<.01
        and (abs(e.CenterOfMass.z-7.9)<.01 or abs(e.CenterOfMass.z-(TOP-PLATE))<.01)
        and e.BoundBox.XMin>=-6.01 and e.BoundBox.XMax<=6.01
        and e.BoundBox.YMin>=-8.01 and e.BoundBox.YMax<=8.01]
    s=s.makeFillet(2,junctions).fuse(key)
    for x in (-22,22):
        s=s.cut(Part.makeCylinder(2.75,7,V(x,0,TOP-6)))
        s=s.cut(Part.makeCylinder(5,PLATE-2.5,V(x,0,TOP-PLATE)))
    s=s.removeSplitter()
    # Recess replaces projecting hook: 6mm wide, 5.5mm deep, rounded pocket.
    uncut_volume=s.Volume
    cutter=box(6,18,18,(-3,2.5,9))
    cutter=cutter.makeFillet(1.2,cutter.Edges)
    s=s.cut(cutter)
    # User sketch: upper left and lower right tabs overlap the channel mouth.
    # Flat-backed tabs have semicircular free ends when viewed from the rear.
    for side,z in ((-1,22),(1,15)):
        tab=box(3.5,2,2.8,(-3.5 if side==-1 else 0,6.8,z-1.4))
        tip=Part.makeCylinder(1.4,2,V(0,6.8,z),V(0,1,0))
        tab=tab.fuse(tip).removeSplitter()
        tab=tab.makeFillet(.35,[e for e in tab.Edges if e.BoundBox.YLength<.01])
        s=s.fuse(tab)
    s=s.removeSplitter()
    removed_volume=uncut_volume-s.Volume
    assert removed_volume>0
    # Seated cable clearance only; press-in compliance needs physical testing.
    cord=Part.makeCylinder(2,12,V(0,4.7,12))
    assert s.common(cord).Volume<1e-7, '4mm seated cable clearance'
    # Test nominal male foot, neck and insertion path without the retaining bolt.
    foot=box(18.5,18.5,1.9,(-9.25,-9.25,1.5))
    neck=box(12,12,6,(-6,-6,-4.5))
    adapter=foot.fuse(neck).removeSplitter()
    assert s.common(adapter).Volume<1e-7
    for dy in (-35,-25,-15,-5,0):
        moving=adapter.copy();moving.translate(V(0,dy,0))
        assert s.common(moving).Volume<1e-7
    pin=Part.makeCylinder(1.5,35,V(-17.5,-12,2.7),pin_axis)
    assert s.common(pin).Volume<1e-7
    moving=foot.copy();moving.translate(V(0,-3,0))
    assert moving.common(pin).Volume>0
    # Rear stop and retaining lips prevent rearward/downward escape.
    moving=foot.copy();moving.translate(V(0,2,0));assert s.common(moving).Volume>0
    moving=foot.copy();moving.translate(V(0,0,-.5));assert s.common(moving).Volume>0
    for x in (-22,22):
        head=Part.makeCylinder(4.75,2.75,V(x,0,TOP-5.25))
        shaft=Part.makeCylinder(2.5,8,V(x,0,TOP-2.5))
        tool=Part.makeCylinder(1.75,TOP-2.5,V(x,0,0))
        assert max(s.common(a).Volume for a in (head,shaft,tool))<1e-7
    doc=App.newDocument('ShortShoeHangerR016')
    o=add(doc,'PrintableHanger',s,(.9,.65,.25))
    for name,value in [('DropToShoeSeat',DROP),('ChannelWidth',CHANNEL),('ChannelHeight',GAP),('ThroatWidth',THROAT)]:
        o.addProperty('App::PropertyLength',name,'Design dimensions');setattr(o,name,value)
    a=add(doc,'NominalAdapterEnvelope_NOT_FOR_PRINT',adapter,(.35,.4,.45));a.Visibility=False
    a=add(doc,'RetainingBoltEnvelope_NOT_FOR_PRINT',pin,(.3,.3,.3));a.Visibility=False
    doc.recompute();native=OUT/'short-shoe-hanger-r016.FCStd';doc.saveAs(str(native));App.closeDocument(doc.Name)
    doc=App.openDocument(str(native));Gui.activateWorkbench('PartWorkbench');Gui.updateGui()
    view=Gui.activeDocument().activeView();view.setCameraOrientation(App.Rotation(V(),V(0,0,1),V(.45,1,.15),'ZYX').Q)
    view.fitAll();Gui.updateGui();view.saveImage(str(OUT/'hanger.png'),1400,1000,'White');doc.save();App.closeDocument(doc.Name)
    with zipfile.ZipFile(native) as z:assert z.testzip() is None and 'Document.xml' in z.namelist()
    doc=App.openDocument(str(native));assert doc.getObject('PrintableHanger').Shape.isValid();App.closeDocument(doc.Name)
    # Side-down: layers span the drop and retaining lips. Supports may still be needed.
    printable=s.copy();printable.rotate(V(),V(0,1,0),90)
    bb=printable.BoundBox;printable.translate(V(-bb.XMin,-bb.YMin,-bb.ZMin))
    mesh=MeshPart.meshFromShape(Shape=printable,LinearDeflection=.025,AngularDeflection=.12,Relative=False)
    assert mesh.isSolid();mesh.write(str(OUT/'short-shoe-hanger-r016.stl'))
    printable.exportStep(str(OUT/'short-shoe-hanger-r016.step'))
    back=Part.read(str(OUT/'short-shoe-hanger-r016.step'))
    assert back.isValid() and len(back.Solids)==1 and abs(back.Volume-printable.Volume)<s.Volume*1e-7
    report=dict(status='pass',units='mm',cable_diameter_checked_mm=4,channel_width_mm=6,channel_depth_mm=5.5,channel_length_mm=18,tab_count=2,tab_side_gap_mm=1.6,removed_volume_mm3=removed_volume,plate_thickness_mm=PLATE,plate_reduction_percent=30,drop_mm=DROP,channel_mm=[CHANNEL,GAP],throat_mm=THROAT,
        nominal_foot_mm=[18.5,18.5,1.9],nominal_neck_width_mm=12,rail_fastener_spacing_mm=44,
        tests=['4mm seated cable clearance','valid single solid','nominal adapter insertion','front bolt retention','rear stop','downward lip capture','M5 bolt and tool access','native ZIP and reopen','STEP roundtrip','solid STL'],
        limitations='Cable tuck-in routing and jacket compatibility unverified; unmeasured actual adapter; print fit and load capacity unverified. Tighten adapter locking wheel. Retaining cross-bolt is required.',
        documents_saved_and_closed=True)
    (OUT/'validation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report),flush=True)
def run():
    code=1
    try:build();code=0
    except Exception:(OUT/'error.txt').write_text(traceback.format_exc());traceback.print_exc()
    finally:
        for name in list(App.listDocuments()):App.closeDocument(name)
        os._exit(code)
QtCore.QTimer.singleShot(0,run);app.exec()
