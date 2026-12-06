from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys, os, json
import numpy as np
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(root/'tools/cad'))
from solid_load_case import run
out=root/'generated/enclosure/r046-light-integral-drop'
os.environ['OMP_NUM_THREADS']='1'
def solve(i):
    c=dict(E_MPa=2000,poisson=.35,fixed_boxes_mm=[[a,-10.01,9.999,b,10.01,10.001] for a,b in [(-45.01,-34.99),(34.99,45.01)]],
           load_boxes_mm=[[a,100.1,-47.301,b,119.9,-47.299] for a,b in [(-9.15,-6.76),(6.76,9.15)]],
           force_N=(5*np.eye(6)[i,:3]).tolist(),moment_Nmm=(50*np.eye(6)[i,3:]).tolist())
    folder=out/f'case-{i}'
    run(out/'after.step',c,root/'.cad-tools/FreeCAD_1.1.4-Windows-x86_64-py311/bin',folder,3)
    return json.loads((folder/'result.json').read_text())['mean_u_mm']
if __name__=='__main__':
    with ThreadPoolExecutor(2) as pool: u=np.asarray(list(pool.map(solve,range(6))))
    values=np.linalg.norm(u,axis=1)
    fig,axs=plt.subplots(1,2,figsize=(8,3.4),layout='constrained')
    for ax,title,vals in zip(axs,['5 N force at shoe','50 N·mm torque at shoe'],[values[:3],values[3:]]):
        bars=ax.bar(['Along rail','Along arm','Vertical'],vals,color='#b87536')
        ax.bar_label(bars,fmt='%.3f')
        ax.set_ylim(0,max(vals)*1.25)
        ax.set_title(title)
        ax.set_ylabel('Mean shoe translation (mm)')
    fig.savefig(out/'loads.png',dpi=155)
    print('Downward deflection magnitude',abs(u[2,2]))
