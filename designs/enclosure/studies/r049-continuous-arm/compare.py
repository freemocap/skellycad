"""Compute lower-shoe translation and best-fit rigid tilt from six load cases."""
from pathlib import Path
import json
import numpy as np
from matplotlib import pyplot as plt
out=Path(__file__).resolve().parents[4]/'generated/enclosure'
fig,axes=plt.subplots(1,3,figsize=(9,3.3),layout='constrained')
for j,rev in enumerate(['r048-cruciform-drop','r049-continuous-arm']):
    folder=out/rev
    m=(folder/'case-0/arm.msh').read_text().splitlines()
    p=np.loadtxt(m[m.index('$Nodes')+2:m.index('$EndNodes')])
    xyz={int(i):x for i,*x in p}
    translation=[];rotation=[]
    for i in range(6):
        path=folder/f'case-{i}'
        translation.append(json.loads((path/'result.json').read_text())['mean_u_mm'])
        raw=(path/'arm.dat').read_text().split('displacements')[1].split('\n\n',1)[1].strip().split('\n\n')[0]
        data=np.loadtxt(raw.splitlines())
        offsets=np.array([xyz[int(k)] for k in data[:,0]])
        offsets-=offsets.mean(axis=0)
        inertia=np.eye(3)*(offsets**2).sum()-offsets.T@offsets
        rotation.append(np.linalg.solve(inertia,np.cross(offsets,data[:,1:]).sum(axis=0)))
    values=[abs(translation[2][2]),np.linalg.norm(translation[:3],2),np.rad2deg(np.linalg.norm(rotation[3:],2))]
    print(rev,values)
    for ax,val,title in zip(axes,values,['5 N down\nVertical travel (mm)','5 N, any direction\nWorst travel (mm)','50 N·mm, any axis\nWorst shoe tilt (deg)']):
        bars=ax.bar(['R048','R049'][j],val,color=['#a8afb3','#ad7439'][j])
        ax.bar_label(bars,fmt='%.3f')
        ax.set_title(title,fontsize=11)
        ax.margins(y=.2)
fig.savefig(folder/'comparison.png',dpi=155)

