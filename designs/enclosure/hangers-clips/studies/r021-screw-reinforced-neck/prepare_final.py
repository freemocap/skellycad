from pathlib import Path
import trimesh,numpy as np,manifold3d as md,json,hashlib
ROOT=Path(__file__).resolve().parents[4]
OUT=ROOT/'generated/enclosure/r021-screw-reinforced-neck'
def solid(mesh):
    x=md.Mesh(np.asarray(mesh.vertices,dtype=np.float32),np.asarray(mesh.faces,dtype=np.uint32),tolerance=.0001);x.merge();a=md.Manifold(x);assert a.status()==md.Error.NoError;return a
original=ROOT/'designs/enclosure/references/twist-in-m5-user/2020 Clip Twist_In M5.stl'
head=solid(trimesh.load_mesh(original)).trim_by_plane((0,1,0),48.925)
head=head.rotate((90,0,0)).translate((0,2.5,31.5-48.925))
# Builder STL is side-down and translated to positive coordinates.
body=trimesh.load_mesh(OUT/'short-shoe-hanger-r021.stl')
# Body native bounds x[-13.5,13.5],y[-15,15],z[0,31.5].
body.apply_translation((0,-15,-13.5))
body.apply_transform(trimesh.transformations.rotation_matrix(np.radians(-90),(0,1,0)))
a=solid(body).simplify(.01)
# The numerical overlap is internal to the existing neck and block.
bridge=md.Manifold.cube((4,4,.2)).translate((-2,-2,31.4))
joined=a+bridge+head
assert joined.status()==md.Error.NoError
# Reinforcing M2.5x16 socket screw, seat Z34.7, tip Z18.7.
original_joined=joined
shaft=md.Manifold.cylinder(17,1.35,1.35,64).translate((0,0,18.2))
# Open-sided saddle avoids 0.1mm walls around a 4.5mm screw head.
saddle=md.Manifold.cube((4.8,6,4)).translate((-2.4,-3,34.7))
nut_slot=md.Manifold.cube((5.3,12,2.3)).translate((-2.65,-3.1,18.9))
joined=joined-shaft-saddle-nut_slot
assert joined.status()==md.Error.NoError
screw_head=md.Manifold.cylinder(2.5,2.25,2.25,64).translate((0,0,34.7))
screw_shank=md.Manifold.cylinder(16,1.25,1.25,64).translate((0,0,18.7))
screw=screw_head+screw_shank
assert (joined ^ screw).volume()<.0001
assert (screw-original_joined).volume()<.001, 'Screw exceeds original exterior'
# Seated nut uses a 5mm AF hexagon, 2mm high; hole is nominal major diameter.
angles=np.radians(np.arange(6)*60+30)
polygon=np.stack((5/np.sqrt(3)*np.cos(angles),5/np.sqrt(3)*np.sin(angles)),axis=1)
nut=md.CrossSection([polygon]).extrude(2).translate((0,0,19.2))
nut=nut-md.Manifold.cylinder(3,1.25,1.25,64).translate((0,0,18.7))
assert (joined ^ nut).volume()<.0001
for y in (0,2,4,6,8,10):
 assert (joined ^ nut.translate((0,y,0))).volume()<.0001
# Neck exterior remains unchanged apart from the central bore.
neck_before=original_joined.trim_by_plane((0,0,1),31.5).trim_by_plane((0,0,-1),-33)
neck_after=joined.trim_by_plane((0,0,1),31.5).trim_by_plane((0,0,-1),-33)
expected=neck_before-shaft
assert ((neck_after-expected)+(expected-neck_after)).volume()<.001
(OUT/'reinforcement.json').write_text(json.dumps(dict(screw='M2.5 x 16 socket head',head_diameter_mm=4.5,head_height_mm=2.5,head_seat_z_mm=34.7,head_recess_below_top_mm=.3,shaft_clearance_diameter_mm=2.7,nut='M2.5 hex, 5mm AF x 2mm thick',nut_pocket_mm=[5.3,12,2.3],screw_tip_z_mm=18.7,nut_bottom_z_mm=19.2,assembly_clearance=True,nut_insertion_clearance=True,screw_inside_original_envelope=True,neck_exterior_preserved=True),indent=2))
m=joined.to_mesh();mesh=trimesh.Trimesh(np.asarray(m.vert_properties)[:,:3],np.asarray(m.tri_verts))
assert mesh.is_watertight and mesh.is_winding_consistent and len(mesh.split())==1
mesh.export(OUT/'final-installed.stl')
c=joined.trim_by_plane((0,-1,0),0).to_mesh()
trimesh.Trimesh(np.asarray(c.vert_properties)[:,:3],np.asarray(c.tri_verts)).export(OUT/'cutaway-reference.stl')
mesh.apply_transform(trimesh.transformations.rotation_matrix(np.radians(90),(0,1,0)))
mesh.apply_translation(-mesh.bounds[0]);mesh.export(OUT/'short-shoe-hanger-r021.stl')
(OUT/'mesh-validation.json').write_text(json.dumps(dict(watertight=True,winding_consistent=True,bodies=1,neck_exterior_preserved=True,head_modified_for_recess=True,source_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),volume_mm3=joined.volume()),indent=2))
print('Union valid',joined.volume())
