"""Six linear load cases per design; combine tensor fields for orientation envelopes."""
from pathlib import Path
import sys,json,os
from concurrent.futures import ThreadPoolExecutor
import numpy as np
root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'tools/cad'))
from solid_load_case import run
out=root/'generated/enclosure/r034-parallel-drop'
bin=root/'.cad-tools/FreeCAD_1.1.4-Windows-x86_64-py311/bin'
os.environ['OMP_NUM_THREADS']='1'
variants=['straight','solid','relieved']
def solve(v):
    dy,dz=(50,-11.2) if v=='straight' else (0,-50)
    fixed=[[a,100.5,2.899,b,120,2.901] for a,b in [(-9.2,-6.5),(6.5,9.2)]]
    lips=[[a,100.1+dy,2.699+dz,b,119.9+dy,2.701+dz] for a,b in [(-9.49,-6.76),(6.76,9.49)]]
    for i in range(6):
        case=dict(E_MPa=2000,poisson=.35,fixed_boxes_mm=fixed,load_boxes_mm=lips,
                  force_N=(5*np.eye(6)[i,:3]).tolist(),moment_Nmm=(50*np.eye(6)[i,3:]).tolist())
        dest=out/v/str(i)
        run(out/(v+'.step'),case,bin,dest,2.5)
if __name__=='__main__':
    with ThreadPoolExecutor(3) as pool:list(pool.map(solve,variants))
