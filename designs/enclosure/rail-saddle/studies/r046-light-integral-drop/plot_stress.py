"""Render surface von Mises stress and pointwise worst-direction load envelopes."""
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
out=Path(__file__).resolve().parents[4]/'generated/enclosure/r046-light-integral-drop'
fig,axes=plt.subplots(1,3,figsize=(11,3.7))
for folder in [out]:
    mesh=(folder/'case-0/arm.msh').read_bytes()
    lines=mesh.decode().splitlines()
    arr=np.loadtxt(lines[lines.index('$Nodes')+2:lines.index('$EndNodes')])
    xyz=np.zeros((int(arr[:,0].max())+1,3))
    xyz[arr[:,0].astype(int)]=arr[:,1:]
    triangles=[]
    for line in lines[lines.index('$Elements')+2:lines.index('$EndElements')]:
        values=list(map(int,line.split()))
        if values[1]==9:
            a,b,c,d,e,f=values[-6:]
            triangles.extend([(a,d,f),(d,b,e),(f,e,c),(d,e,f)])
    tri=np.array(triangles)
    stress=[];displacements=[]
    for i in range(6):
        case=folder/f'case-{i}'
        assert mesh==(case/'arm.msh').read_bytes()
        displacements.append(json.loads((case/'result.json').read_text())['mean_u_mm'])
        block=(case/'arm.frd').read_text().split(' -4  STRESS')[1].split(' -3')[0]
        field=np.zeros((len(xyz),6))
        for line in block.splitlines():
            if line.startswith(' -1'):
                field[int(line[3:13])]=[float(line[k:k+12]) for k in range(13,85,12)]
        field[:,:3]-=field[:,:3].mean(axis=1)[:,None]
        field*=np.sqrt([1.5]*3+[3]*3)
        stress.append(field)
    basis=np.stack(stress,axis=-1)
    fields=[np.linalg.norm(basis[:,:,2],axis=1)]
    for sub in (basis[:,:,:3],basis[:,:,3:]):
        fields.append(np.linalg.svd(sub,compute_uv=False)[:,0])
    u=np.array(displacements)
    faces=xyz[tri]
    look=np.array([.9,.55,-.48]);look/=np.linalg.norm(look)
    right=np.cross([0,0,1],look);right/=np.linalg.norm(right)
    up=np.cross(look,right)
    order=np.argsort(faces.mean(axis=1)@look)
    projected=faces[order]@np.stack([right,up],axis=1)
    norm=Normalize(0,1,clip=True)
    for row,values in enumerate(fields):
        ax=axes[row]
        colors=plt.cm.inferno(norm(values[tri[order]].mean(axis=1)))
        ax.add_collection(PolyCollection(projected,facecolors=colors,edgecolors=colors,linewidths=.12))
        ax.autoscale(); ax.set_aspect('equal');ax.axis('off')
        ax.set_title(["5 N downward","5 N, worst direction","50 N·mm, worst axis"][row],fontsize=10)
fig.subplots_adjust(left=.01,right=.99,top=.90,bottom=.23)
cax=fig.add_axes([.33,.12,.34,.023])
fig.colorbar(ScalarMappable(norm=norm,cmap='inferno'),cax=cax,orientation='horizontal',extend='max',label='Surface von Mises stress (MPa)')
fig.savefig(out/'stress.png',dpi=155,bbox_inches='tight')
