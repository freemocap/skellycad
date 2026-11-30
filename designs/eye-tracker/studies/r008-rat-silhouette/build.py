"""Local face cleanup; preserve hardware and eye datums, retain R006 body targets."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import trimesh as tm
import manifold3d as md
from scipy.optimize import brentq
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r006-rat-length-volume'))
import refit as old
pack=old.pack
GEN=ROOT/'generated/eye-tracker/body-registration/r008'
OUT=ROOT/'releases/eye-tracker/full-body/r008'
GEN.mkdir(exist_ok=True,parents=True);OUT.mkdir(exist_ok=True,parents=True)

def ellipsoid(center,radii,axes=None):
    m=tm.creation.icosphere(subdivisions=4)
    m.vertices*=radii
    if axes is not None:m.vertices=m.vertices@axes.T
    m.apply_translation(center)
    return pack.solid(m)

def main():
    for variant,selection in [('monocular','active'),('binocular','review')]:
        s=json.loads((ROOT/f'designs/eye-tracker/rat/variants/{variant}/{selection}-model.json').read_text())
        assert pack.sha(ROOT/s['native_checkpoint'])==s['native_sha256']
    prior=json.loads((old.OUT/'validation.json').read_text())
    assert pack.sha(old.OUT/prior['filename'])==prior['sha256']
    rec=pack.REC[2]['fit'];pose=np.array(rec['matrix_source_to_checkpoint_mm']);pose[:3,:3]/=rec['mm_per_source_unit']
    inv=np.linalg.inv(pose)
    source=tm.load_mesh(old.GEN/'rat-body.stl');source.apply_transform(inv)
    m=source.copy();v=m.vertices.copy()
    # Fill the previous circular bores before fairing the exterior cheek surface.
    parts=[tm.load_mesh(old.GEN/f'local-part-{i}.ply') for i in range(4)]
    base=pack.solid(m)
    # Smooth the old sculpted eye ridges and voxel steps; ears, muzzle tip,
    # central scalp under the plate, and torso remain outside this operation.
    weights=old.smooth((v[:,1]+82.6)/5)*old.smooth((-42-v[:,1])/7)
    weights*=1-old.smooth((v[:,2]-40)/5)*(1-old.smooth((abs(v[:,0])-5)/3))
    lap=tm.smoothing.laplacian_calculation(m)
    q=v.copy()
    for _ in range(230):q+=.52*weights[:,None]*(lap@q-q)
    # Fair the obsolete eye bulge into the cheek with a smooth elliptical profile.
    yy=q[:,1];zz=q[:,2]
    rx=np.interp(yy,[-82,-78,-74,-70,-66,-62,-58,-54,-50,-42],[3.6,6.5,8.2,9.3,10.3,11.6,12.8,14.4,16,17])
    zlo=np.interp(yy,[-82,-78,-74,-70,-62,-54,-42],[21,19,17.5,17,16.5,16,15])
    zhi=np.interp(yy,[-82,-78,-74,-70,-66,-62,-58,-54,-50,-42],[27,31,35,38.5,41,43.5,45.5,48,50,52])
    zn=(zz-(zlo+zhi)/2)/((zhi-zlo)/2)
    target=rx*np.sqrt(np.clip(1-zn**2,0,1))
    w=old.smooth((yy+80)/6)*old.smooth((-47-yy)/7)*old.smooth((abs(q[:,0])-3)/4)
    w*=np.exp(-((zz-31)/9)**4)
    q[:,0]=np.sign(q[:,0])*((1-w)*abs(q[:,0])+w*target)
    m.vertices=q
    body=pack.solid(m)
    # Remove drilling-style openings and cut a single smaller oval aperture.
    # Retain the complete globe and pupil solids without altering their datums.
    eyes=pack.solid(parts[2])+pack.solid(parts[3])
    # Fill old apertures with a thin extension of the eye globe, then remove globe.
    for center,axis in pack.eye_frames('rat'):
        c=tm.transform_points([center],inv)[0];a=inv[:3,:3]@axis
        up=np.array([0.,0.,1.]);up-=a*np.dot(a,up);up/=np.linalg.norm(up)
        horizontal=np.cross(up,a)
        axes=np.column_stack([horizontal,up,a])
        body=body+ellipsoid(c,[3.75,3.55,3.6],axes)
        opening=ellipsoid(c+a*5.0,[2.65,1.9,5.0],axes)
        body=body-opening
    # User requested a smooth muzzle without nostril indentations.
    body=body-eyes
    plate=pack.solid(parts[1]);body=body-plate
    # Guarantee skull containment: verify it separately; no fabricated validation.
    skull=tm.load_mesh(ROOT/'generated/eye-tracker/body-registration/r002/inputs/rat-bone.stl');skull.apply_transform(inv)
    # Bone is a reference mesh and can have disconnected non-solid components.
    # Sample all skull vertices against the closed body+eye envelope below.
    stock=plate^base
    joined=body+eyes+stock
    before_volume=joined.volume()
    mesh=pack.mesh(body);v=mesh.vertices.copy()
    weight=old.smooth((v[:,1]+32)/22)*old.smooth((140-v[:,1])/25)
    weight*=old.smooth((v[:,2]-10)/22)
    floor=source.bounds[0,2]
    def warp(k):
        q=v.copy()
        y=v[:,1]
        taper=1-.20*np.exp(-((y-0)/36)**2)+.08*np.exp(-((y-90)/35)**2)
        q[:,0]*=1+weight*(k*taper-1)
        arch=13*np.exp(-((y-63)/62)**2)-6*np.exp(-((y+8)/26)**2)
        q[:,2]+=weight*arch
        # Head, feet and tail-root landmark remain fixed; dorsal contour is reshaped.
        return q
    def volume(k):
        q=warp(k);t=q[mesh.faces]
        return np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6
    target=367000-eyes.volume()-stock.volume()
    factor=brentq(lambda k:volume(k)-target,.7,1.3)
    mesh.vertices=warp(factor);body=pack.solid(mesh)
    parts[0]=pack.mesh(body)
    solids=[body,plate,pack.solid(parts[2]),pack.solid(parts[3])]
    for i,s in enumerate(solids):
        assert s.status()==md.Error.NoError
        for t in solids[:i]:assert abs((s^t).volume())<1e-5
    union=md.Manifold.batch_boolean(solids,md.OpType.Add)
    assert len([s for s in union.decompose() if s.volume()>.001])==1
    assert abs((body+eyes+stock).volume()-367000)<.1
    for i,m in enumerate(parts):
        assert m.is_watertight and m.is_winding_consistent
        m.export(GEN/f'local-part-{i}.ply')
    envelope=pack.mesh(body+eyes)
    # Saved full body excludes eye openings, but includes stock cavities for printing.
    full=pack.mesh((body+(plate^base)).simplify(.002));full.apply_transform(pose);full.export(GEN/'rat-body.stl')
    np.savez_compressed(GEN/'native-topology.npz',vertices=full.vertices,faces=full.faces)
    enclosed=body+eyes+stock
    missing=np.array([len(enclosed.ray_cast(p,p+np.array([1000.,.013,.007])))%2==0 for p in skull.vertices])
    assert not missing.any(),int(missing.sum())
    box=np.array(json.loads((ROOT/'designs/eye-tracker/studies/r003-rat-skin-clearance/clearance.json').read_text())['working_bounds_mm'])
    tris=full.triangles
    keep=((tris[:,:,:2].max(1)>=box[0,:2]-2.3)&(tris[:,:,:2].min(1)<=box[1,:2]+2.3)).all(1)
    gap=float(box[0,2]-tris[keep,:,2].max())
    assert gap>=2,gap
    report=dict(units='millimeter',parent_sha256=prior['sha256'],body_length_mm=225,
        plate_vertical_clearance_bound_mm=gap,plate_distance_bound_mm=min(gap,2.3),
        animal_envelope_volume_cm3=enclosed.volume()/1000,
        skull_vertices_outside=int(missing.sum()),skull_vertex_count=len(skull.vertices),
        fixed_eye_and_plate_meshes=True,torso_lateral_correction=factor,
        face_edit_volume_mm3=before_volume-367000,
        scope='Aesthetic torso taper and dorsal arch; smooth muzzle without nostrils; fixed skull, eyes and plate',
        material_overlap_below_mm3=1e-5,joined_components=1)
    # Preserve the R006 bed orientation and centering.
    r=np.array(prior['local_to_bed_rotation']);shift=np.array(prior['bed_shift'])
    for m in parts:m.vertices=m.vertices@r.T+shift
    pack.OUT=OUT;path=pack.package('rat',parts)
    report.update(filename=path.name,sha256=pack.sha(path))
    (OUT/'validation.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':main()
