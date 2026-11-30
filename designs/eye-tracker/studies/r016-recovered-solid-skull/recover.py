from pathlib import Path
import sys,json,hashlib,numpy as np,trimesh as tm,manifold3d as md
from scipy.spatial import cKDTree
ROOT=Path(__file__).resolve().parents[4];G=ROOT/'generated/eye-tracker/body-registration/r016'
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'));import package as p
source=ROOT/'generated/eye-tracker/collections/2026-11-09/rat-anatomy-prints/rat-skull-mandible-fused-r02.stl'
expected='f865f739e290739afcfe2f2b3ef1b8e622042c08952acad6abd593d00db5e52f'
assert p.sha(source)==expected
registration=json.loads((ROOT/'designs/eye-tracker/rat/anatomy/history/r012-skull-registration/registration.json').read_text());T=np.array(registration['source_to_atlas'])
m=tm.load_mesh(source);original=m.copy();m.apply_transform(T)
assert abs(np.linalg.det(T[:3,:3])-1)<1e-10
bone=p.solid(m);parts=[]
for i in [1,2,3]:
 d=np.load(G.parent/f'r014/rat-part-{i}.npz');parts.append(p.solid(tm.Trimesh(d['vertices'],d['faces'],process=False)))
plate,white,black=parts
# Assembly-only attachments; the saved filled braincase and jaw are not rebuilt.
connections=[]
for eye in white.decompose():
 a=m.vertices;b=p.mesh(eye).vertices;dist,ix=cKDTree(a).query(b);j=int(np.argmin(dist));q,r=a[ix[j]],b[j];u=r-q;u/=np.linalg.norm(u)
 rod=tm.creation.cylinder(radius=1.125,segment=np.array([q-u*1.125,r+u*1.125]),sections=48)
 bone=bone+p.solid(rod);connections.append(dict(diameter_mm=2.25,endpoints=[q.tolist(),r.tolist()]))
parts=[bone-plate-white-black,plate,white,black]
for i,s in enumerate(parts):
 mesh=p.mesh(s);assert mesh.is_watertight
 np.savez_compressed(G/f'rat-part-{i}.npz',vertices=mesh.vertices,faces=mesh.faces)
report=dict(source=str(source),source_sha256=expected,existing_revision='ET-RAT-SKULL-PRINT-R02',source_to_atlas=T.tolist(),source_frame='standard aligned R01; saved R12 rigid transform applies to all source variants',no_new_skull_fill=True,no_skull_remesh=True,no_smoothing=True,source_volume_mm3=original.volume,assembly_changes='Two local eye attachments and material-interface partition only',connections=connections,filled_probe_count=0,parts=[dict(volume_mm3=s.volume(),watertight=p.mesh(s).is_watertight,components=len(s.decompose())) for s in parts])
old=json.loads((ROOT/'designs/eye-tracker/rat/anatomy/print-layouts/r002-skull-print/validation.json').read_text())
probes=np.array(old['braincase_probes_mm']);assert original.contains(probes).all();mapped=tm.transform_points(probes,T);assert p.mesh(md.Manifold.batch_boolean(parts,md.OpType.Add)).contains(mapped).all();report['filled_probe_count']=len(probes)
assert len(parts[0].decompose())==1
(G/'solid-report.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
