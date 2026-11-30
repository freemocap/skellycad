from pathlib import Path
import trimesh
import numpy as np
from matplotlib import pyplot as plt
from matplotlib.collections import PolyCollection
from matplotlib.colors import to_rgb
out=Path(__file__).resolve().parents[4]/"generated/enclosure/r053-snap-shoe"
m=trimesh.load_mesh(out/"snap-shoe.stl")
assert m.is_volume and len(m.split())==1
adapter,clip=[trimesh.load_mesh(out/(name+"-view.stl")) for name in ("adapter","clip")]
fig,axes=plt.subplots(1,2,figsize=(10,4))
for ax,direction,exploded,title in zip(axes,[(.7,1,.8),(.8,.65,-.55)],[False,True],["Receiver on the original clip","Snap interface · separated"]):
    look=np.array(direction);look/=np.linalg.norm(look)
    right=np.cross([0,0,1],look);right/=np.linalg.norm(right)
    uv=np.stack([right,np.cross(look,right)],axis=1)
    faces=[];colors=[]
    for mesh,color,offset in [(adapter,"#daa153",0),(clip,"#3496a2",-18 if exploded else 0)]:
        faces.extend(mesh.triangles+[0,0,offset])
        colors.extend(np.array(to_rgb(color))*np.clip(.72+.28*(mesh.face_normals@np.array([.5,-.3,.8])),.35,1)[:,None])
    faces=np.asarray(faces);order=np.argsort(faces.mean(axis=1)@look)
    cs=np.array(colors)[order]
    ax.add_collection(PolyCollection(faces[order]@uv,facecolors=cs,edgecolors=cs,linewidths=.35))
    ax.autoscale();ax.set_aspect("equal");ax.axis("off");ax.set_title(title)
fig.tight_layout();fig.savefig(out/"snap-shoe.png",dpi=170)
