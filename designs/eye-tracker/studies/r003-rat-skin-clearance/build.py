"""Extend the tapered base below the rat plate's working features in local coordinates."""
import hashlib
import json
import sys
import zipfile
from pathlib import Path

import FreeCAD as App
import FreeCADGui as Gui
import MeshPart
import Part
from PySide import QtWidgets

ROOT = Path(__file__).resolve().parents[4]
PARENT = ROOT/'generated/eye-tracker/body-registration/r002'
OUT = PARENT.parent/'r003'
sys.path.insert(0,str(ROOT/'tools/cad'))
from process_lifecycle import finish_isolated

def build():
    OUT.mkdir(exist_ok=True)
    for variant,selection in [('monocular','active'),('binocular','review')]:
        record=json.loads((ROOT/f'designs/eye-tracker/rat/variants/{variant}/{selection}-model.json').read_text())
        assert hashlib.sha256((ROOT/record['native_checkpoint']).read_bytes()).hexdigest()==record['native_sha256']
    base=PARENT/'rat-adult-fit.FCStd'
    assert hashlib.sha256(base.read_bytes()).hexdigest().upper()=='7E19B717719FDBD7C94E93939189459F91ED0C212D5ECD499A08D0B5A3717131'
    Gui.showMainWindow()
    Gui.getMainWindow().hide()
    QtWidgets.QApplication.instance().setQuitOnLastWindowClosed(False)
    doc=App.openDocument(str(base))
    plate=doc.Baseplate
    frame=plate.Placement
    original=plate.Shape.copy()
    original.Placement=App.Placement()
    split=.70
    cutbox=Part.makeBox(50,30,50,App.Vector(-25,split,-25))
    lower=original.cut(cutbox)
    upper=original.common(cutbox)
    section,=[f for f in upper.Faces if abs(f.BoundBox.YMin-split)<1e-6 and f.BoundBox.YLength<1e-5]
    lift=App.Vector(0,2,0)
    extension=section.extrude(lift)
    upper.translate(lift)
    revised=lower.fuse(extension).fuse(upper).removeSplitter()
    assert revised.isValid() and len(revised.Solids)==1
    assert abs(revised.Volume-original.Volume-extension.Volume)<1e-4
    # The lowest point of the working features is the underside of the rear tab (local y=0.935109).
    # Include all solid material above y=0.93 to conservatively cover that feature and the tray.
    work=original.common(Part.makeBox(50,30,50,App.Vector(-25,.93,-25)))
    work.translate(lift)
    work.Placement=frame.multiply(work.Placement)
    box=work.optimalBoundingBox(False)
    revised.Placement=frame
    plate.Shape=revised
    doc.recompute()
    name=OUT/'rat-adult-fit-raised-plate.FCStd'
    doc.saveAs(str(name))
    with zipfile.ZipFile(name) as z: assert 'Document.xml' in z.namelist() and z.testzip() is None
    App.closeDocument(doc.Name)
    doc=App.openDocument(str(name))
    assert len(doc.Objects)==7 and doc.Baseplate.Shape.isValid() and doc.FittedBody.Mesh.isSolid()
    MeshPart.meshFromShape(Shape=doc.Baseplate.Shape,LinearDeflection=.025,AngularDeflection=.12,Relative=False).write(str(OUT/'plate.stl'))
    doc.FittedBody.Mesh.write(str(OUT/'body.stl'))
    App.closeDocument(doc.Name)
    data=dict(working_bounds_mm=[[box.XMin,box.YMin,box.ZMin],[box.XMax,box.YMax,box.ZMax]],
              local_lift_mm=2,world_shift_mm=list(frame.Rotation.multVec(lift)),split_y_mm=split,
              extension_volume_mm3=extension.Volume,native_sha256=hashlib.sha256(name.read_bytes()).hexdigest())
    (OUT/'plate.json').write_text(json.dumps(data,indent=2))
    print(data,flush=True)
try:
    build()
except Exception:
    import traceback
    traceback.print_exc()
    finish_isolated(1)
finish_isolated(0)
