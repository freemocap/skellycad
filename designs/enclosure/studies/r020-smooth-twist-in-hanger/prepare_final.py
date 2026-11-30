from pathlib import Path
import trimesh,numpy as np,manifold3d as md,json,hashlib
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/enclosure/r020-smooth-twist-in-hanger'
def solid(mesh):
    x=md.Mesh(np.asarray(mesh.vertices,dtype=np.float32),np.asarray(mesh.faces,dtype=np.uint32),tolerance=.0001);x.merge();a=md.Manifold(x);assert a.status()==md.Error.NoError;return a
original=ROOT/'designs/enclosure/references/twist-in-m5-user/2020 Clip Twist_In M5.stl'
head=solid(trimesh.load_mesh(original)).trim_by_plane((0,1,0),48.925)
head=head.rotate((90,0,0)).translate((0,2.5,31.5-48.925))
# Builder STL is side-down and translated to positive coordinates.
body=trimesh.load_mesh(OUT/'short-shoe-hanger-r020.stl')
# Body native bounds x[-13.5,13.5],y[-15,15],z[0,31.5].
body.apply_translation((0,-15,-13.5))
body.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90),(0,1,0)))
a=solid(body).simplify(.01)
# The numerical overlap is internal to the existing neck and block.
bridge=md.Manifold.cube((4,4,.2)).translate((-2,-2,31.4))
joined=a+bridge+head
assert joined.status()==md.Error.NoError
exposed=joined.trim_by_plane((0,0,1),31.5)
assert abs(exposed.volume()-head.volume())<.001
m=joined.to_mesh();mesh=trimesh.Trimesh(np.asarray(m.vert_properties)[:,:3],np.asarray(m.tri_verts))
assert mesh.is_watertight and mesh.is_winding_consistent and len(mesh.split())==1
mesh.export(OUT/'final-installed.stl')
mesh.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90),(0,1,0)))
mesh.apply_translation(-mesh.bounds[0]);mesh.export(OUT/'short-shoe-hanger-r020.stl')
(OUT/'mesh-validation.json').write_text(json.dumps(dict(watertight=True,winding_consistent=True,bodies=1,head_volume_preserved=True,source_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),volume_mm3=joined.volume()),indent=2))
print('Union valid',joined.volume())
