from pathlib import Path
import sys,json
import numpy as np,trimesh as tm,manifold3d as md
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'))
import package as p
G=ROOT/'generated/eye-tracker/body-registration/r014'
def load(path):
 d=np.load(path);return tm.Trimesh(d['vertices'],d['faces'],process=False)
def rod(a,b,r):
 u=b-a;u/=np.linalg.norm(u);m=tm.creation.cylinder(radius=r,segment=np.array([a-u*r,b+u*r]),sections=32);return p.solid(m)
m=load(G/'manifold.npz');s=p.solid(m);connections=[]
# Retain all anatomical components. Add local links, never replace the exterior.
cs=sorted(s.decompose(),key=lambda x:abs(x.volume()),reverse=True)
base=cs.pop(0)
for c in cs:
 if c.volume()<0:base=base+c;continue
 a=p.mesh(base).vertices;b=p.mesh(c).vertices;dist,ix=cKDTree(a).query(b);j=np.argmin(dist)
 r=.8 if c.volume()>100 else .4
 if dist[j]>0:
  link=rod(a[ix[j]],b[j],r);base=base+c+link
  connections.append(dict(kind='jaw' if c.volume()>100 else 'scan island',diameter_mm=2*r,gap_mm=float(dist[j]),ends=[a[ix[j]].tolist(),b[j].tolist()]))
 else:
  ball=tm.creation.icosphere(subdivisions=2,radius=r);ball.apply_translation(b[j]);base=base+c+p.solid(ball)
  connections.append(dict(kind="touching scan island",diameter_mm=2*r,gap_mm=0,center=b[j].tolist()))
white=p.solid(tm.util.concatenate([load(G.parent/'r013'/f'{side}Sclera.npz') for side in ['Left','Right']]))
black=p.solid(tm.util.concatenate([load(G.parent/'r013'/f'{side}Cornea.npz') for side in ['Left','Right']]))
for c in white.decompose():
 a=p.mesh(base).vertices;b=p.mesh(c).vertices;dist,ix=cKDTree(a).query(b);j=np.argmin(dist)
 base=base+rod(a[ix[j]],b[j],1.125)
 connections.append(dict(kind='eye attachment',diameter_mm=2.25,gap_mm=float(dist[j]),ends=[a[ix[j]].tolist(),b[j].tolist()]))
plate=p.solid(tm.load_mesh(ROOT/'generated/eye-tracker/body-registration/r002/inputs/rat-plate.stl'))
parts=[base-white-black-plate,plate,white-black,black]
report={'connections':connections,'voxelized':False,'smoothed':False,'parts':[]}
for i,s in enumerate(parts):
 m=p.mesh(s);assert m.is_watertight and s.status()==md.Error.NoError
 np.savez_compressed(G/f'rat-part-{i}.npz',vertices=m.vertices,faces=m.faces)
 report['parts'].append(dict(watertight=True,volume_mm3=s.volume(),components=len(s.decompose())))
combined=md.Manifold.batch_boolean(parts,md.OpType.Add)
report['assembled_components']=[c.volume() for c in combined.decompose()]
# Quantify local topology cleanup before adding disclosed print connectors.
src=load(G.parent/'r013/ExistingSkull.npz');repaired=load(G/'manifold.npz')
for label,pts,target in [('original_vertices_to_repair',src.vertices,repaired),('repair_vertices_to_original',repaired.vertices,src)]:
 _,distance,_=tm.proximity.closest_point(target,pts)
 report[label]={'max_mm':float(distance.max()),'p99_mm':float(np.percentile(distance,99))}
(G/'solid-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
