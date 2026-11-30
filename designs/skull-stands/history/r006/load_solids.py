"""Analytical stem-only fixtures for matching vertical load comparisons."""
import FreeCAD as A
import Part
import json,math,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];GEN=ROOT/'generated/skull-stands/r003'
for sp,rod,base in [('mouse',3.2,8),('rat',4.,9)]:
    for rev in ['before','after']:
        d=A.newDocument(sp+rev)
        values=json.loads((GEN/f'{sp}-stem-sections.json').read_text())
        if rev=='before':values=json.loads((GEN.parent/'r002'/f'{sp}-stem-sections.json').read_text())
        wires=[]
        for i,center in enumerate(values['centers']):
            rx=values.get('radii_x',values.get('radii'))[i]
            ry=values.get('radii_y',values.get('radii'))[i]
            if abs(rx-ry)<1e-8:edge=Part.makeCircle(rx,A.Vector(*center),A.Vector(0,0,1))
            else:edge=Part.Ellipse(A.Vector(*center),rx,ry).toShape()
            wires.append(Part.Wire([edge]))
        top=values['centers'][-1][2]
        shape=Part.makeLoft(wires,True,True)
        shape=shape.common(Part.makeBox(100,100,top-base,A.Vector(-50,-50,base))).removeSplitter()
        assert shape.isValid() and len(shape.Solids)==1
        o=d.addObject('PartDesign::Feature','Stem');o.Shape=shape;d.recompute()
        path=GEN/f'{sp}-{rev}.FCStd';d.saveAs(str(path));shape.exportStep(str(GEN/f'{sp}-{rev}.step'))
        with zipfile.ZipFile(path) as z:assert z.testzip() is None
        A.closeDocument(d.Name)
        case=dict(E_MPa=2000,poisson=.35,force_N=[0,0,-1],moment_Nmm=[0,4.2 if rev=='before' else 0,0],
          fixed_boxes_mm=[[-50,-50,base-.01,50,50,base+.01]],load_boxes_mm=[[-50,-50,top-.01,50,50,top+.01]],
          scope='1 N vertical at x=0; base junction clamped; rigid cradle load transfer; homogeneous isotropic assumed material')
        (GEN/f'{sp}-{rev}-case.json').write_text(json.dumps(case,indent=2))
