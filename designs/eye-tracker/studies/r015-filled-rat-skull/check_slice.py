from pathlib import Path
import re,json
ROOT=Path(__file__).resolve().parents[4]
GEN=ROOT/'generated/eye-tracker/body-registration/r015'
OUT=ROOT/'releases/eye-tracker/four-model-project/r015'
file=GEN/'slice-exact/plate_1.gcode'
active=False;tool=None;xy=[None,None];lo=[1e4,1e4];hi=[-1e4,-1e4];counts=[0]*4;objects=set()
for line in file.open(encoding='utf-8'):
    if line.startswith(';LAYER_CHANGE'):active=True
    if line.startswith('; filament used [g]'):grams=line.split('=')[1].strip()
    if line.startswith('; estimated printing time (normal mode)'):time=line.split('=')[1].strip()
    if line.startswith('; total layer number:'):layers=int(line.split(':')[1])
    if line.startswith('; printing object '):objects.add(line.partition(' id:')[0].strip())
    if re.match(r'^T[0-3]\b',line):tool=int(line[1])
    if not active or not line.startswith(('G0 ','G1 ','G2 ','G3 ')):continue
    vals={k:float(v) for k,v in re.findall(r'\b([XYE])(-?[\d.]+)',line.partition(';')[0])}
    old=xy.copy()
    for i,k in enumerate('XY'):
        if k in vals:xy[i]=vals[k]
    if vals.get('E',0)<=0 or old==xy or None in old+xy:continue
    counts[tool]+=1
    for i in range(2):lo[i]=min(lo[i],old[i],xy[i]);hi[i]=max(hi[i],old[i],xy[i])
assert min(counts)>0 and len(objects)==4
assert lo[0]>=.5 and lo[1]>=1 and hi[0]<=270.5 and hi[1]<=271,(lo,hi)
report=dict(slicer='Snapmaker Orca 2.4.1',arrange=False,orient=False,layers=layers,filament_g_by_tool=grams,estimated_time=time,
    objects=sorted(objects),extruding_moves_by_tool=counts,deposited_endpoint_xy_bounds_mm=[lo,hi],physical_print_verified=False,
    log_note='Slicer emitted calc_exclude_triangles diagnostics and an output-directory creation notice; exit 0, all four objects sliced and deposited endpoints independently checked. Physical print pending.')
(OUT/'slice-validation.json').write_text(json.dumps(report,indent=2))
validation=json.loads((OUT/'validation.json').read_text());validation['sliced']=True;(OUT/'validation.json').write_text(json.dumps(validation,indent=2))
print(json.dumps(report,indent=2))
