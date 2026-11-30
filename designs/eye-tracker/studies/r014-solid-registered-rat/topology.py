"""Separate coincident manifold sheets without moving a vertex or changing a triangle."""
from pathlib import Path
import numpy as np
import trimesh as tm
import manifold3d as md
import json
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/eye-tracker/body-registration/r014'
d=np.load(OUT.parent/'r013/ExistingSkull.npz')
v,f=d['vertices'],d['faces']
m=tm.Trimesh(v,f,process=False)
edges=m.edges;unique=m.edges_unique_inverse
order=np.argsort(unique,kind='stable');counts=np.bincount(unique);starts=np.r_[0,np.cumsum(counts)]
parent=np.arange(len(f)*3)
def root(a):
    while parent[a]!=a:
        parent[a]=parent[parent[a]];a=parent[a]
    return a
def union(a,b):
    aa,bb=root(a),root(b)
    if aa!=bb:parent[bb]=aa
def join(a,b):
    fa,ea=divmod(int(a),3);fb,eb=divmod(int(b),3)
    # Oppositely directed edge occurrences share endpoints in reverse order.
    assert np.array_equal(edges[a],edges[b][::-1])
    union(fa*3+ea,fb*3+(eb+1)%3)
    union(fa*3+(ea+1)%3,fb*3+eb)
normals=m.face_normals
for i,count in enumerate(counts):
    ids=order[starts[i]:starts[i+1]]
    if count==2:join(*ids)
    else:
        assert count==4
        pos=[q for q in ids if edges[q,0]<edges[q,1]]
        neg=[q for q in ids if edges[q,0]>edges[q,1]]
        assert len(pos)==len(neg)==2
        direct=sum(normals[p//3]@normals[n//3] for p,n in zip(pos,neg))
        reverse=sum(normals[p//3]@normals[n//3] for p,n in zip(pos,neg[::-1]))
        if reverse>direct:neg=neg[::-1]
        for a,b in zip(pos,neg):join(a,b)
roots=np.array([root(i) for i in range(len(parent))])
_,first,inv=np.unique(roots,return_index=True,return_inverse=True)
newv=v[f.ravel()[first]];newf=inv.reshape((-1,3))
assert np.array_equal(newv[newf],v[f])
result=tm.Trimesh(newv,newf,process=False)
solid=md.Manifold(md.Mesh64(newv,np.asarray(newf,dtype=np.uint64)))
report=dict(original_triangles=len(f),new_triangles=len(newf),original_vertices=len(v),new_vertices=len(newv),
    triangle_coordinates_identical=True,watertight=result.is_watertight,winding=result.is_winding_consistent,
    manifold_status=str(solid.status()),volume_mm3=result.volume,original_volume_mm3=m.volume,
    components=[dict(faces=len(c.faces),volume_mm3=c.volume,closed=c.is_watertight) for c in result.split(only_watertight=False)])
np.savez_compressed(OUT/'topology-repaired.npz',vertices=newv,faces=newf)
(OUT/'topology-report.json').write_text(json.dumps(report,indent=2))
print(json.dumps({k:v for k,v in report.items() if k!='components'},indent=2))

# Canonical manifold output resolves the remaining touching edge topology locally.
canonical=solid.to_mesh64()
closed=tm.Trimesh(canonical.vert_properties[:,:3],canonical.tri_verts,process=False)
assert closed.is_watertight
np.savez_compressed(OUT/'manifold.npz',vertices=closed.vertices,faces=closed.faces)
