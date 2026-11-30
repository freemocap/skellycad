"""Analytical stem-only fixtures for matching vertical load comparisons."""
import FreeCAD as A
import Part
import json,math,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];GEN=ROOT/'generated/skull-stands/r002'
for sp,rod,base in [('mouse',3.2,8),('rat',4.,9)]:
    for rev in ['before','after']:
        d=A.newDocument(sp+rev)
        values=json.loads((GEN/f'{sp}-stem-sections.json').read_text())
        wires=[]
        for i,(center,radius) in enumerate(zip(values['centers'],values['radii'])):
            if rev=='before':
                t=i/24;center=[-5-11*math.sin(math.pi*t),0,base-1+(74-base+1)*t];radius=rod*(1-.18*t)
            edge=Part.makeCircle(radius,A.Vector(*center),A.Vector(0,0,1))
            wires.append(Part.Wire([edge]))
        shape=Part.makeLoft(wires,True,True)
        shape=shape.common(Part.makeBox(100,100,74-base,A.Vector(-50,-50,base))).removeSplitter()
        assert shape.isValid() and len(shape.Solids)==1
        o=d.addObject('PartDesign::Feature','Stem');o.Shape=shape;d.recompute()
        path=GEN/f'{sp}-{rev}.FCStd';d.saveAs(str(path));shape.exportStep(str(GEN/f'{sp}-{rev}.step'))
        with zipfile.ZipFile(path) as z:assert z.testzip() is None
        A.closeDocument(d.Name)
        case=dict(E_MPa=2000,poisson=.35,force_N=[0,0,-1],moment_Nmm=[0,5 if rev=='before' else 4.2,0],
          fixed_boxes_mm=[[-50,-50,base-.01,50,50,base+.01]],load_boxes_mm=[[-50,-50,73.99,50,50,74.01]],
          scope='1 N vertical at x=0; base junction clamped; rigid cradle load transfer; homogeneous isotropic assumed material')
        (GEN/f'{sp}-{rev}-case.json').write_text(json.dumps(case,indent=2))
