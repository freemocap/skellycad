from pathlib import Path
import FreeCAD as A,Mesh,numpy as np,json,hashlib
R=Path.cwd();out=R/'generated/eye-tracker/body-registration/r014';out.mkdir(parents=True,exist_ok=True)
p=R/'designs/eye-tracker/rat/anatomy/history/r014-registered-eyes/checkpoints/ET-RAT-REGISTERED-EYES-R14.FCStd'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='5a9495e51fc661f8e05590fc776eacbd2c366c92530c47074aa5c401a3a9cbf8'
d=A.openDocument(str(p));m=d.ExistingSkull.Mesh.copy();A.closeDocument(d.Name)
print('before',m.isSolid(),m.CountFacets,flush=True)
m.removeNonManifolds();m.removeNonManifoldPoints();m.fixDegenerations();m.fillupHoles(10000);m.harmonizeNormals()
print('after',m.isSolid(),m.hasNonManifolds(),m.CountFacets,flush=True)
pts,faces=m.Topology
np.savez_compressed(out/'local-repair.npz',vertices=np.array([[p.x,p.y,p.z] for p in pts]),faces=np.array(faces))
(out/'local-repair.json').write_text(json.dumps(dict(solid=m.isSolid(),faces=m.CountFacets,nonmanifold=m.hasNonManifolds()),indent=2))
