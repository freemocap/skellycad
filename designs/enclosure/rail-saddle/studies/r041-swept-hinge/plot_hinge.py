"""Compare hinge deformation under the illustrative 50 N pivot load."""
from pathlib import Path
import json
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
out=Path(__file__).resolve().parents[4]/'generated/enclosure/r040-reinforced-hinge'
fig,axes=plt.subplots(1,2,figsize=(8,3.6))
for ax,rev,title in zip(axes,['r040','r041'],['Reinforced hinge','Rounded hinge']):
    folder=out/('test-'+rev)
    if rev=='r041': folder=out.parent/'r041-swept-hinge'/'test-r041'
    result=json.loads((folder/'result.json').read_text())
    lines=(folder/'arm.msh').read_text().splitlines()
    nodes=np.loadtxt(lines[lines.index('$Nodes')+2:lines.index('$EndNodes')])
    xyz=np.zeros((int(nodes[:,0].max())+1,3))
    xyz[nodes[:,0].astype(int)]=nodes[:,1:]
    triangles=[]
    for line in lines[lines.index('$Elements')+2:lines.index('$EndElements')]:
        v=list(map(int,line.split()))
        if v[1]==9:
            a,b,c,d,e,f=v[-6:]
            triangles.extend([(a,d,f),(d,b,e),(f,e,c),(d,e,f)])
    tri=np.array(triangles)
    pts=xyz[tri].mean(axis=1)
    tri=tri[(pts[:,0]>24)&(pts[:,1]<-7)]
    frd=(folder/'arm.frd').read_text().split(' -4  STRESS')[1].split(' -3')[0]
    vm=np.zeros(len(xyz))
    for line in frd.splitlines():
        if line.startswith(' -1'):
            sx,sy,sz,xy,yz,zx=[float(line[k:k+12]) for k in range(13,85,12)]
            vm[int(line[3:13])]=np.sqrt(((sx-sy)**2+(sy-sz)**2+(sz-sx)**2)/2+3*(xy**2+yz**2+zx**2))
    look=np.array([.8,-1,.22]);look/=np.linalg.norm(look)
    right=np.cross([0,0,1],look);right/=np.linalg.norm(right)
    faces=xyz[tri]
    order=np.argsort(faces.mean(axis=1)@look)
    colors=plt.cm.inferno(np.clip(vm[tri[order]].mean(axis=1)/5,0,1))
    ax.add_collection(PolyCollection(faces[order]@np.stack([right,np.cross(look,right)],axis=1),facecolors=colors,edgecolors=colors,linewidths=.12))
    ax.autoscale();ax.set_aspect('equal');ax.axis('off')
    ax.set_title(f"{title}\n{abs(result['mean_load_uz_mm']):.3f} mm at loaded bores")
fig.colorbar(ScalarMappable(norm=Normalize(0,5),cmap='inferno'),ax=axes,extend='max',label='von Mises stress (MPa)')
fig.savefig(out.parent/'r041-swept-hinge'/'hinge-comparison.png',dpi=150,bbox_inches='tight')

