"""Compare saved corner and midpoint layouts on identical sampling grids."""
from pathlib import Path
import json
import numpy as np
from geometry import grid
from optimize import metrics

ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/enclosure/r008-ar0234-midpoints'
paths={'corners':ROOT/'generated/enclosure/r007-ar0234-28mm', 'midpoints':OUT}
report={}
for name,path in paths.items():
    cs=json.loads((path/'selected-layout.json').read_text())['cameras']
    assert len(cs)==5
    assert all(c['focal_mm']==2.8 and c['pixels']==[1920,1200] and c['sensor_mm']==[5.76,3.6] for c in cs)
    assert all(250<=c['position_mm'][2]<=300 for c in cs[:4])
    assert cs[-1]['position_mm']==[250,250,450]
    report[name]={'floor':metrics(cs,grid(3.125,floor=True)),
                  'height_slices':[]}
    for z in (0,25,50,75,100,150,200):
        pts=grid(6.25,floor=True);pts[:,2]=z
        report[name]['height_slices'].append(dict(height_mm=z,coverage=metrics(cs,pts)))
    validation=json.loads((path/'cad-validation.json').read_text())
    assert validation['status']=='pass'
    report[name]['exact_geometric_coverage']=validation['exact_geometric_coverage']
    report[name]['native_sha256']=validation['native_sha256']
report['scope']='Same optics, height bounds, top center and objective; separately optimized poses. Floor sampled at 3.125mm; CAD volumes exact for ideal frustums.'
(OUT/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({name:{'floor':report[name]['floor'],'volumes':report[name]['exact_geometric_coverage']} for name in paths},indent=2))
