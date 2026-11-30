"""Preserve original Street rat proportions with uniform scale and separate eyes."""
from pathlib import Path
import sys,json
import numpy as np
import trimesh as tm
import manifold3d as md
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'))
import package as pack
GEN=ROOT/'generated/eye-tracker/body-registration/r009'
OUT=ROOT/'releases/eye-tracker/full-body/r009'
GEN.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)

def main():
    rec=pack.REC[2]['fit'];source=Path(rec['source'])
    assert pack.sha(source)==rec['sha256']
    for variant,selection in [('monocular','active'),('binocular','review')]:
        s=json.loads((ROOT/f'designs/eye-tracker/rat/variants/{variant}/{selection}-model.json').read_text())
        assert pack.sha(ROOT/s['native_checkpoint'])==s['native_sha256']
    pieces=tm.load_mesh(source).split(only_watertight=False)
    skin=max(pieces,key=lambda m:len(m.faces))
    assert skin.is_watertight and skin.is_winding_consistent
    eye_caps=[m for m in pieces if len(m.faces)==384]
    assert len(eye_caps)==2
    nose=np.array(rec['source_nose'])
    estimated=np.r_[0,rec['approx_tail_root_source_yz']]
    root=skin.vertices[np.argmin(np.linalg.norm(skin.vertices-estimated,axis=1))].copy()
    scale=190/np.linalg.norm((root-nose)[1:])
    assert abs(np.linalg.norm(((root-nose)*scale)[1:])-190)<1e-8
    skin.vertices*=scale
    original=skin.copy();original.export(GEN/'original-uniform.ply')
    # Curl only the distal tail, retaining the original torso, limbs and face.
    start=120.;radius=32.
    v=skin.vertices.copy();sel=v[:,1]>start;x=v[sel,0];theta=(v[sel,1]-start)/radius
    skin.vertices[sel,0]=radius*(1-np.cos(theta))+x*np.cos(theta)
    skin.vertices[sel,1]=start+radius*np.sin(theta)-x*np.sin(theta)
    assert np.array_equal(skin.vertices[~sel],v[~sel])
    body=pack.solid(skin)
    pose=np.array(rec['matrix_source_to_checkpoint_mm']);pose[:3,:3]/=rec['mm_per_source_unit']
    inv=np.linalg.inv(pose)
    whites=[];blacks=[];eyes=[];eye_records=[]
    for cap in eye_caps:
        pts=cap.vertices*scale
        fit=np.linalg.lstsq(np.c_[2*pts,np.ones(len(pts))],np.sum(pts**2,axis=1),rcond=None)[0]
        c=fit[:3];rad=float(np.sqrt(fit[3]+c@c))
        sign=np.sign(c[0]);a=inv[:3,:3]@pack.eye_frames('rat')[0 if sign>0 else 1][1]
        globe=tm.creation.icosphere(subdivisions=4,radius=rad);globe.apply_translation(c)
        globe=pack.solid(globe)
        cyl=tm.creation.cylinder(radius=1.45,height=12,sections=64)
        cyl.apply_transform(tm.geometry.align_vectors([0,0,1],a));cyl.apply_translation(c+6*a)
        black,white=globe.split(pack.solid(cyl))
        eyes.append(globe);whites.append(white);blacks.append(black)
        body=body-globe
        eye_records.append(dict(center_mm=c.tolist(),radius_mm=rad,axis=a.tolist(),fit='least-squares sphere fitted to original sculpt eye cap; not skull-registered'))
    # Preserve plate geometry at its new scalp position; translate, never scale it.
    plate=tm.load_mesh(ROOT/'generated/eye-tracker/body-registration/r003/plate.stl')
    old_eye_mid=np.mean(np.array(rec['left_right_source'])*rec['mm_per_source_unit'],axis=0)
    new_eye_mid=np.mean(np.array(rec['left_right_source'])*scale,axis=0)
    delta_local=new_eye_mid-old_eye_mid
    delta_world=pose[:3,:3]@delta_local
    box=np.array(json.loads((ROOT/'designs/eye-tracker/studies/r003-rat-skin-clearance/clearance.json').read_text())['working_bounds_mm'])
    box+=delta_world
    worldskin=skin.copy();worldskin.apply_transform(pose)
    tris=worldskin.triangles;guard=2.3
    keep=((tris[:,:,:2].max(1)>=box[0,:2]-guard)&(tris[:,:,:2].min(1)<=box[1,:2]+guard)).all(1)
    lift=max(0,float(tris[keep,:,2].max()+2.4-box[0,2]))
    shift=delta_world+np.array([0,0,lift])
    plate.apply_translation(shift);plate.apply_transform(inv)
    platesolid=pack.solid(plate)
    overlap=(platesolid^pack.solid(skin)).volume()
    assert overlap>.01,overlap
    body=body-platesolid
    solids=[body,platesolid,whites[0]+whites[1],blacks[0]+blacks[1]]
    for i,s in enumerate(solids):
        assert s.status()==md.Error.NoError
        for other in solids[:i]:assert abs((s^other).volume())<1e-5
    joined=md.Manifold.batch_boolean(solids,md.OpType.Add)
    assert len([s for s in joined.decompose() if s.volume()>.001])==1
    parts=[pack.mesh(s) for s in solids]
    for i,m in enumerate(parts):
        assert m.is_watertight and m.is_winding_consistent
        m.export(GEN/f'local-part-{i}.ply')
    skin.export(GEN/'body-original-local.stl')
    worldskin.export(GEN/'body-original-world.stl')
    envelope=pack.solid(skin)+eyes[0]+eyes[1]
    hull=tm.convex.convex_hull(np.vstack([m.vertices for m in parts])).vertices
    options=[]
    for deg in np.arange(-90,91,.5):
        a=np.deg2rad(deg);r=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
        options.append((np.ptp(hull@r.T,axis=0)[:2].max(),deg))
    deg=min(options)[1];a=np.deg2rad(deg);r=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
    for m in parts:m.vertices=m.vertices@r.T
    vv=np.vstack([m.vertices for m in parts]);lo=vv.min(0);hi=vv.max(0)
    bedshift=np.r_[[135.5,136]-(lo[:2]+hi[:2])/2,-lo[2]]
    for m in parts:m.apply_translation(bedshift)
    assert (hi-lo)[:2].max()<270
    pack.OUT=OUT;target=pack.package('rat',parts)
    report=dict(units='millimeter',source=str(source),source_sha256=rec['sha256'],
        uniform_mm_per_source_unit=scale,nose_tailroot_length_mm=190,
        landmark_nose_mm=(nose*scale).tolist(),landmark_tailroot_mm=(root*scale).tolist(),
        original_uniform_volume_cm3=original.volume/1000,animal_envelope_volume_cm3=envelope.volume()/1000,
        torso_limbs_face_original_vertices_unchanged=True,added_nostril_cuts=False,
        tail_bend_start_y_mm=start,tail_bend_radius_mm=radius,eyes=eye_records,
        plate_translation_world_mm=shift.tolist(),skull_reference_translation_world_mm=delta_world.tolist(),
        plate_vertical_clearance_bound_mm=float(box[0,2]+lift-tris[keep,:,2].max()),plate_spatial_clearance_bound_mm=guard,
        plate_body_intersection_mm3=overlap,dimensions_mm=(hi-lo).tolist(),
        placement_rotation=r.tolist(),placement_shift=bedshift.tolist(),
        material_overlap_below_mm3=1e-5,joined_components=1,
        skull_eye_registration_validated=False,physical_print_verified=False,slice_verified=False,
        filename=target.name,sha256=pack.sha(target))
    (OUT/'validation.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2),flush=True)
if __name__=='__main__':main()
