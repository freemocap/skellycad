"""Render surface von Mises stress and pointwise worst-direction load envelopes."""
import json
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r034-parallel-drop'))
from loads import out as prior
out=prior.parent/'r035-longitudinal-window'
variants=['solid','previous','rotated']
fig,axes=plt.subplots(3,3,figsize=(10,8))
summary={}
for col,v in enumerate(variants):
    folder={'solid':prior/'solid','previous':prior/'relieved','rotated':out/'relieved'}[v]
    mesh=(folder/'0/arm.msh').read_bytes()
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
        case=folder/str(i)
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
    summary[v]=dict(gravity_uz_mm=u[2,2],worst_force_displacement_mm=np.linalg.norm(u[:3],2),
                    peak_MPa=[float(s.max()) for s in fields])
    faces=xyz[tri]
    look=np.array([.24,1,-.2]);look/=np.linalg.norm(look)
    right=np.cross([0,0,1],look);right/=np.linalg.norm(right)
    up=np.cross(look,right)
    order=np.argsort(faces.mean(axis=1)@look)
    projected=faces[order]@np.stack([right,up],axis=1)
    norm=Normalize(0,1,clip=True)
    for row,values in enumerate(fields):
        ax=axes[row,col]
        colors=plt.cm.inferno(norm(values[tri[order]].mean(axis=1)))
        ax.add_collection(PolyCollection(projected,facecolors=colors,edgecolors=colors,linewidths=.12))
        ax.autoscale(); ax.set_aspect('equal');ax.axis('off')
        ax.set_title(f'Peak {values.max():.2f} MPa',fontsize=10)
for ax,title in zip(axes[0],['Solid drop','Crosswise window','Lengthwise window']):
    ax.text(.5,1.29,title,transform=ax.transAxes,ha='center',fontsize=14,weight='bold')
for y,label in zip([.77,.51,.25],['5 N downward','5 N in any direction','50 N·mm twist\nabout any axis']):
    fig.text(.01,y,label,fontsize=11,va='center')
fig.subplots_adjust(left=.18,right=.94,top=.87,bottom=.13,hspace=.38)
cax=fig.add_axes([.33,.065,.43,.018])
fig.colorbar(ScalarMappable(norm=norm,cmap='inferno'),cax=cax,orientation='horizontal',extend='max',label='Surface von Mises stress (MPa)')
fig.savefig(out/'stress-comparison.png',dpi=155,bbox_inches='tight')
(out/'comparison.json').write_text(json.dumps(summary,indent=2))
print(summary)

