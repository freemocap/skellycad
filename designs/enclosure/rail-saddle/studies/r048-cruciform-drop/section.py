"""Compare mid-stem slices directly from the bed-oriented print meshes."""
from pathlib import Path
import numpy as np
import trimesh
import matplotlib.pyplot as plt
root=Path(__file__).resolve().parents[4]/'generated/enclosure'
fig, axes=plt.subplots(1,2,figsize=(6.8,3.4),layout='constrained')
for ax,rev,title in zip(axes,['r045-integral-drop','r048-cruciform-drop'],['Solid baseline','Cruciform drop']):
    mesh=trimesh.load(root/rev/'saddle-arm.stl')
    cut=mesh.section([0,0,1],[0,0,34])
    polygons=[]
    for loop in cut.discrete:
        if loop[:,1].mean()>-85:continue
        x=loop[:,0];y=-loop[:,1]-110
        area=abs(np.sum(x[:-1]*y[1:]-x[1:]*y[:-1]))/2
        polygons.append((area,x,y))
    polygons.sort(key=lambda p:-p[0])
    assert len(polygons)==2
    for i,(_,x,y) in enumerate(polygons):ax.fill(x,y,color='#be8441' if i==0 else 'white')
    area=polygons[0][0]-polygons[1][0]
    ax.set(xlim=(-18,18),ylim=(-22,18),aspect='equal',title=f'{title}  ·  {area:.0f} mm²')
    ax.axis('off')
    print(rev,area,mesh.volume/1000)
fig.suptitle('Same-scale cross-section through the drop')
fig.savefig(root/'r048-cruciform-drop/section.png',dpi=170)
