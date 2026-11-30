"""Check all deposited XY path endpoints after the first layer marker in the U1 slice."""
import re
from package import *
for sp in ['mouse','rat']:
    file=GEN/f'r004/slice-{sp}/plate_1.gcode'
    active=False;tool=None;xy=[None,None];lo=[1e4,1e4];hi=[-1e4,-1e4];counts=[0]*4
    for line in file.open(encoding='utf-8'):
        if line.startswith(';LAYER_CHANGE'):active=True
        if line.startswith('; filament used [g]'):grams=line.split('=')[1].strip()
        if line.startswith('; estimated printing time (normal mode)'):time=line.split('=')[1].strip()
        if line.startswith('; total layer number:'):layers=int(line.split(':')[1])
        if re.match(r'^T[0-3]\b',line):tool=int(line[1])
        if not active or not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
        vals={k:float(v) for k,v in re.findall(r'\b([XYE])(-?[\d.]+)',line.partition(';')[0])}
        old=xy.copy()
        for i,k in enumerate('XY'):
            if k in vals:xy[i]=vals[k]
        if vals.get('E',0)<=0 or old==xy or None in old+xy:continue
        counts[tool]+=1
        for i in range(2):
            lo[i]=min(lo[i],old[i],xy[i]);hi[i]=max(hi[i],old[i],xy[i])
    print(sp,lo,hi,counts,grams,time,flush=True)
    assert min(counts)>0
    assert lo[0]>=.5 and lo[1]>=1 and hi[0]<=270.5 and hi[1]<=271
    report=dict(slicer='Snapmaker Orca 2.4.1',nozzle_mm=.4,layers=layers,filament_g_by_tool=grams,estimated_time=time,
                extruding_moves_by_tool=counts,deposited_endpoint_xy_bounds_mm=[lo,hi],physical_print_verified=False)
    (OUT/f'{sp}-slice.json').write_text(json.dumps(report,indent=2))

