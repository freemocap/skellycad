"""Curl the distal rat tail using a cylindrical bend with an unchanged centerline arc length."""
from pathlib import Path
import sys
import json
import numpy as np
import trimesh as tm
import manifold3d as md

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'r004-four-material-bodies'))
import package as pack
from verify_preview import read_parts
OUT=ROOT/'releases/eye-tracker/full-body/r005'
GEN=ROOT/'generated/eye-tracker/body-registration/r005'
SOURCE=ROOT/'releases/eye-tracker/full-body/r004'
RADIUS=34.
START=155.

def bend(vertices):
    result=vertices.copy()
    selected=vertices[:,1]>START
    x=vertices[selected,0]
    theta=(vertices[selected,1]-START)/RADIUS
    result[selected,0]=RADIUS*(1-np.cos(theta))+x*np.cos(theta)
    result[selected,1]=START+RADIUS*np.sin(theta)-x*np.sin(theta)
    return result

def main():
    record=json.loads((SOURCE/'rat-validation.json').read_text())
    assert pack.sha(SOURCE/record['filename'])==record['sha256']
    parts=read_parts(SOURCE/record['filename'])
    rec=pack.REC[2]['fit']
    pose=np.array(rec['matrix_source_to_checkpoint_mm'])
    pose[:3,:3]/=rec['mm_per_source_unit']
    inv=np.linalg.inv(pose)
    for m in parts.values():
        m.vertices=(m.vertices-np.array(record['placement_shift']))@np.array(record['placement_rotation'])
        m.apply_transform(inv)
    gray=parts[pack.NAMES[0]]
    original=pack.solid(gray)
    tail,torso=original.split_by_plane((0,1,0),START)
    moved=pack.mesh(tail);moved.vertices=bend(moved.vertices)
    tail_solid=pack.solid(moved)
    overlap=(tail_solid^torso).volume()
    assert abs(overlap)<1e-5,overlap
    before=gray.vertices.copy()
    gray.vertices=bend(gray.vertices)
    assert np.array_equal(gray.vertices[before[:,1]<=START],before[before[:,1]<=START])
    solids=[pack.solid(m) for m in parts.values()]
    for i,m in enumerate(solids):
        for other in solids[:i]:assert abs((m^other).volume())<1e-5
    joined=md.Manifold.batch_boolean(solids,md.OpType.Add)
    volumes=[c.volume() for c in joined.decompose()]
    print('Largest union component',max(volumes),flush=True)
    assert len([v for v in volumes if v>.001])==1
    body=tm.load_mesh(ROOT/'generated/eye-tracker/body-registration/r002/rat-body.stl')
    body.apply_transform(inv);body.vertices=bend(body.vertices);body.apply_transform(pose)
    assert body.is_watertight and body.is_winding_consistent
    GEN.mkdir(exist_ok=True,parents=True);OUT.mkdir(exist_ok=True,parents=True)
    body.export(GEN/'rat-body.stl')
    for i,m in enumerate(parts.values()):m.export(GEN/f'local-part-{i}.ply')
    hull=tm.convex.convex_hull(np.vstack([m.vertices for m in parts.values()])).vertices
    candidates=[]
    for angle in np.arange(-60,61,.5):
        t=np.deg2rad(angle)
        xy=hull[:,:2]@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]])
        candidates.append((np.ptp(xy,axis=0).max(),angle))
    footprint,angle=min(candidates)
    theta=np.deg2rad(angle)
    rotation=np.array([[np.cos(theta),-np.sin(theta),0],[np.sin(theta),np.cos(theta),0],[0,0,1]])
    for m in parts.values():m.vertices=m.vertices@rotation.T
    v=np.vstack([m.vertices for m in parts.values()]);lo=v.min(0);hi=v.max(0)
    shift=np.r_[[135.5,136]-(lo[:2]+hi[:2])/2,-lo[2]]
    for m in parts.values():m.apply_translation(shift)
    assert np.all(lo[:2]+shift[:2]>=[.5,1]) and np.all(hi[:2]+shift[:2]<=[270.5,271])
    pack.OUT=OUT
    path=pack.package('rat',list(parts.values()))
    report=dict(source_3mf_sha256=record['sha256'],units='millimeter',scale=1,tail_bend_start_local_y_mm=START,
                tail_centerline_radius_mm=RADIUS,bend_angle_deg=float(np.rad2deg((before[:,1].max()-START)/RADIUS)),
                tail_torso_overlap_mm3=overlap,preserved_before_bend_vertex_count=int((before[:,1]<=START).sum()),
                watertight=True,joined_components=1,dimensions_mm=(hi-lo).tolist(),filename=path.name,
                sha256=pack.sha(path),body_sha256=pack.sha(GEN/'rat-body.stl'),
                local_to_bed_rotation=rotation.tolist(),bed_shift=shift.tolist())
    (OUT/'validation.json').write_text(json.dumps(report,indent=2))
    print(report,flush=True)
if __name__=='__main__':main()


