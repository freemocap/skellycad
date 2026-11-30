"""Read-only extraction of exact topology from the preserved R14 anatomy checkpoint."""
from pathlib import Path
import hashlib,json
import numpy as np
import FreeCAD as A
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/eye-tracker/body-registration/r013'
OUT.mkdir(parents=True,exist_ok=True)
base=ROOT/'designs/eye-tracker/rat/anatomy/history/r014-registered-eyes'
record=json.loads((base/'review.json').read_text())
path=base/'checkpoints'/Path(record['native_checkpoint']).name
assert hashlib.sha256(path.read_bytes()).hexdigest()==record['native_sha256']
d=A.openDocument(str(path));report={}
try:
    for name in ['ExistingSkull','LeftSclera','LeftCornea','RightSclera','RightCornea']:
        obj=d.getObject(name)
        assert obj.Placement.isIdentity()
        points,faces=obj.Mesh.Topology
        vertices=np.array([[p.x,p.y,p.z] for p in points],dtype=np.float64)
        triangles=np.array(faces,dtype=np.int64)
        np.savez_compressed(OUT/(name+'.npz'),vertices=vertices,faces=triangles)
        report[name]=dict(label=obj.Label,vertices=len(vertices),triangles=len(triangles),
            topology_sha256=hashlib.sha256(vertices.tobytes()+triangles.tobytes()).hexdigest(),
            native_is_solid=obj.Mesh.isSolid())
finally:A.closeDocument(d.Name)
assert hashlib.sha256(path.read_bytes()).hexdigest()==record['native_sha256']
(OUT/'extraction.json').write_text(json.dumps(dict(checkpoint=str(path),checkpoint_sha256=record['native_sha256'],read_only=True,closed=True,objects=report),indent=2))
print(json.dumps(report,indent=2))
