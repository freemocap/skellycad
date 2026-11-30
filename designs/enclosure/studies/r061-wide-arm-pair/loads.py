"""Compare the three arms under a 5 N shoe load, with identical rail fixtures."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import os
import sys

root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'tools/cad'))
from solid_load_case import run

out=root/'generated/enclosure/r061-wide-arm-pair'
baseline=out.parent/'r052-snug-shoe'
os.environ['OMP_NUM_THREADS']='1'

def solve(job):
    variant,axis,size=job
    folder=baseline if variant=='baseline' else out/variant
    z=-14.3 if variant=='compact' else -47.3
    case=dict(E_MPa=2000,poisson=.35,
              fixed_boxes_mm=[[a,-10.01,9.999,b,10.01,10.001] for a,b in [(-45,-35),(35,45)]],
              load_boxes_mm=[[a,102,z-.001,b,119,z+.001] for a,b in [(-9,-6.8),(6.8,9)]],
              force_N=[0,0,-5] if axis=='gravity' else [5,0,0])
    target=out/'loads'/f'{variant}-{axis}-{size}'
    if not (target/'result.json').exists():
        run(folder/'after.step',case,root/'.cad-tools/FreeCAD_1.1.4-Windows-x86_64-py311/bin',target,size)
    return json.loads((target/'result.json').read_text())['mean_u_mm']

if __name__=='__main__':
    jobs=[(variant,axis,3) for variant in ('baseline','standard','compact') for axis in ('gravity','side')]
    jobs+= [(variant,'gravity',2.4) for variant in ('standard','compact')]
    with ThreadPoolExecutor(2) as pool:
        for job,u in zip(jobs,pool.map(solve,jobs)):
            print(job,u,flush=True)

