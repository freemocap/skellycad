"""Fit the selected display bodies in sculpt coordinates (mm), then restore checkpoint coordinates."""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
import trimesh as tm

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / 'generated/eye-tracker/body-registration/r002'
INPUTS = OUT / 'inputs'
STUDY = Path(__file__).resolve().parent
REC = json.loads((STUDY.parent/'r001-body-registration/registrations.json').read_text())

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def smoothstep(t):
    t = np.clip(t, 0, 1)
    return t*t*(3-2*t)

def local_mesh(path, inverse):
    mesh = tm.load_mesh(path)
    mesh.apply_transform(inverse)
    return mesh

def eye_frames(sp):
    base = ROOT/'designs/eye-tracker'/sp/'anatomy/history'
    p = base/('r004-landmark-eyes' if sp=='mouse' else 'r014-registered-eyes')/'placement.json'
    eyes=json.loads(p.read_text())['eyes']
    if sp=='mouse':
        return [(np.array(e['center_world_mm']),np.array(e['axis_world'])) for e in eyes[::-1]]
    return [(np.array(e['center_mm']),np.array(e['axis'])) for e in eyes]

def fit(sp,key,idx,target,pitch,pad,nose_extension):
    rec=REC[idx]['fit']
    assert digest(Path(rec['source']))==rec['sha256']
    native_to_world=np.array(rec['matrix_source_to_checkpoint_mm'])
    scale=rec['mm_per_source_unit']
    pose=native_to_world.copy()
    pose[:3,:3]/=scale
    inv=np.linalg.inv(pose)
    body=local_mesh(INPUTS/f'{key}-body.stl',inv)
    skull=local_mesh(INPUTS/f'{sp}-bone.stl',inv)
    nose=np.array(rec['source_nose'])*scale
    root_yz=np.array(rec['approx_tail_root_source_yz'])*scale
    # Pick a surface vertex near the visually identified tail junction.
    estimated=np.r_[nose[0],root_yz]
    tail=body.vertices[np.argmin(np.linalg.norm(body.vertices-estimated,axis=1))].copy()
    eye_y=np.mean(rec['left_right_source'],axis=0)[1]*scale
    start=eye_y+(3 if sp=='mouse' else 7)
    delta=np.sqrt(target**2-(nose[2]-tail[2])**2)-(tail[1]-nose[1]+nose_extension)
    def warp(points):
        q=points.copy()
        q[:,1]-=nose_extension*smoothstep((eye_y-2-points[:,1])/(eye_y-2-nose[1]))
        q[:,1]+=delta*smoothstep((points[:,1]-start)/(tail[1]-start))
        # Spread the torso around the midsagittal plane while keeping the feet on the ground.
        w=smoothstep((points[:,1]-start)/(tail[1]-start))
        q[:,0]+=.16*w*(points[:,0]-nose[0])
        q[:,2]+=.14*w*(points[:,2]-tail[2])*np.clip(points[:,2]/max(tail[2],1),0,1)
        return q
    body.vertices=warp(body.vertices)
    nose2,tail2=warp(np.array([nose,tail]))
    cloud=body.voxelized(pitch).points
    hard=skull.voxelized(pitch).points
    floor=np.minimum(cloud.min(0),hard.min(0))-pad-4*pitch
    dims=np.ceil((np.maximum(cloud.max(0),hard.max(0))+pad+4*pitch-floor)/pitch).astype(int)+1
    def mask(points):
        m=np.zeros(dims,bool)
        m[tuple(np.rint((points-floor)/pitch).astype(int).T)]=True
        return m
    shell=mask(cloud)
    shell=ndi.binary_closing(shell,iterations=1)|shell
    # Flood fill each transverse slice to tolerate small surface defects in the input.
    for j in range(shell.shape[1]):
        shell[:,j,:]=ndi.binary_fill_holes(shell[:,j,:])
    shell=ndi.binary_fill_holes(shell)
    bone=mask(hard)
    box=ndi.find_objects(bone, max_label=1)[0]
    sub=tuple(slice(max(0,b.start-15),min(n,b.stop+15)) for b,n in zip(box,dims))
    bone_roi=bone[sub]
    margin=ndi.distance_transform_edt(~bone_roi)*pitch
    shell[sub] |= margin<=pad
    # Limit each opening to a forward cylinder near the exposed corneal cap.
    radius=(1.03 if sp=='mouse' else 2.1)
    for center,axis in eye_frames(sp):
        c=tm.transform_points([center],inv)[0]
        a=inv[:3,:3]@axis
        ci=np.rint((c-floor)/pitch).astype(int)
        reach=int(np.ceil((radius*5)/pitch))
        zone=tuple(slice(max(0,n-reach),min(s,n+reach+1)) for n,s in zip(ci,dims))
        xyz=np.stack(np.broadcast_arrays(*np.ogrid[zone]),axis=-1)*pitch+floor-c
        proj=xyz@a
        bore=(proj>radius*.65)&(np.sum(xyz*xyz,axis=-1)-proj**2<radius**2)
        shell[zone] &= ~bore
    shell=ndi.binary_fill_holes(shell)
    labels,count=ndi.label(shell)
    sizes=np.bincount(labels.ravel());sizes[0]=0
    shell=labels==sizes.argmax()
    field=ndi.gaussian_filter(shell.astype('f4'),sigma=.85)
    vertices,faces,_,_=marching_cubes(field,.5,spacing=(pitch,)*3,allow_degenerate=False)
    result=tm.Trimesh(vertices+floor,faces,process=True)
    # Remove tiny disconnected islands left by thresholding the smoothed boundary.
    if result.body_count > 1:
        result = max(result.split(only_watertight=False), key=lambda part: abs(part.volume))
    if result.volume<0: result.invert()
    # Independently evaluate every skull vertex against the fitted occupancy field.
    sdf=(ndi.distance_transform_edt(field[sub]>=.5)-ndi.distance_transform_edt(field[sub]<.5))*pitch
    coords=((skull.vertices-floor)/pitch-[s.start for s in sub]).T
    dist=ndi.map_coordinates(sdf,coords,order=1)
    result.apply_transform(pose)
    result.export(OUT/f'{sp}-body.stl')
    # Check the actual exported triangle mesh near the trunk junction and nasal tip.
    endpoints_world=tm.transform_points([nose2,tail2],pose)
    closest,_,_=tm.proximity.closest_point(result,endpoints_world)
    actual=tm.transform_points(closest,inv)
    apices=np.array(rec['left_right_apex_mm'])
    axis_hits=[]
    for apex,(_,axis) in zip(apices,eye_frames(sp)):
        hits,_,_=result.ray.intersects_location([apex+axis*.02],[axis])
        axis_hits.append(len(hits))
    basis=np.eye(3) if sp=='rat' else np.array(json.loads((ROOT/'designs/eye-tracker/mouse/anatomy/history/r004-landmark-eyes/placement.json').read_text())['skull_basis_columns'])
    front=(closest[0]-np.array(rec['anterior_skull_proxy_mm']))@basis[:,0]
    data=dict(species=sp,source_sha256=rec['sha256'],body_source=rec['source'],target_chord_mm=target,
        original_side_chord_mm=np.linalg.norm((tail-nose)[1:]),fitted_side_chord_mm=np.linalg.norm(np.diff(actual[:,1:],axis=0)),
        target_nose_root_world_mm=endpoints_world.tolist(),measured_nose_root_world_mm=closest.tolist(),voxel_pitch_mm=pitch,
        designed_bone_padding_mm=pad,skull_vertices_tested=len(dist),skull_vertices_outside=int((dist<0).sum()),
        minimum_grid_distance_at_skull_vertices_mm=float(dist.min()),muzzle_ahead_of_anterior_skull_proxy_mm=front,
        mesh_closed=result.is_watertight,mesh_bodies=result.body_count,corneal_axis_body_hits=axis_hits,
        lengthwise_torso_displacement_mm=delta,mesh_sha256=digest(OUT/f'{sp}-body.stl'))
    (OUT/f'{sp}.json').write_text(json.dumps(data,indent=2))
    print(sp,data,flush=True)

if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    for sp,var,sel in [('mouse','monocular','active'),('rat','monocular','active'),('rat','binocular','review')]:
        manifest=json.loads((ROOT/f'designs/eye-tracker/{sp}/variants/{var}/{sel}-model.json').read_text())
        assert digest(ROOT/manifest['native_checkpoint'])==manifest['native_sha256']
    fit('mouse','candidate-3',3,86,.22,1.05,2.2)
    fit('rat','rat',2,231,.44,1.9,0.)



