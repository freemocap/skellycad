"""Refit torso to 225 mm nose/root chord and 367 cm3 closed animal-envelope volume."""
from pathlib import Path
import sys,json
import numpy as np
import trimesh as tm
import manifold3d as md
from scipy.optimize import brentq

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'r005-curled-rat-tail'))
import build as previous
pack=previous.pack
read_parts=previous.read_parts
OUT=ROOT/'releases/eye-tracker/full-body/r006'
GEN=ROOT/'generated/eye-tracker/body-registration/r006'
R4=ROOT/'releases/eye-tracker/full-body/r004'
SOURCE=ROOT/'generated/eye-tracker/body-registration/r002'
TARGET_VOLUME=367000.
TARGET_LENGTH=225.

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def main():
    record=json.loads((R4/'rat-validation.json').read_text())
    assert pack.sha(R4/record['filename'])==record['sha256']
    parts=read_parts(R4/record['filename'])
    rec=pack.REC[2]['fit']
    pose=np.array(rec['matrix_source_to_checkpoint_mm'])
    pose[:3,:3]/=rec['mm_per_source_unit']
    inv=np.linalg.inv(pose)
    for m in parts.values():
        m.vertices=(m.vertices-np.array(record['placement_shift']))@np.array(record['placement_rotation'])
        m.apply_transform(inv)
    native=tm.load_mesh(SOURCE/'rat-body.stl')
    native.apply_transform(inv)
    anatomy=json.loads((HERE.parent/'r002-adult-body-fit/rat-validation.json').read_text())
    nose,root=tm.transform_points(anatomy['measured_nose_root_world_mm'],inv)
    floor=native.bounds[0,2]
    # The outer eye geometry fills the decorative eye recesses when measuring the animal envelope.
    envelope=pack.solid(native)
    for m in [parts[pack.NAMES[2]],parts[pack.NAMES[3]]]:
        envelope=envelope+pack.solid(m)
    envmesh=pack.mesh(envelope)
    head_boundary=-30.
    transverse_weights=lambda y:smooth((y-head_boundary)/100.)
    def warp(v,k):
        q=v.copy()
        factor=1+(k-1)*transverse_weights(v[:,1])
        q[:,0]*=factor
        q[:,2]=floor+(v[:,2]-floor)*factor
        root_z=floor+(root[2]-floor)*(1+(k-1)*transverse_weights(root[1]))
        delta=np.sqrt(TARGET_LENGTH**2-(root_z-nose[2])**2)-(root[1]-nose[1])
        q[:,1]+=delta*smooth((v[:,1]-head_boundary)/(root[1]-head_boundary))
        bend_start=155+delta
        sel=q[:,1]>bend_start
        x=q[sel,0].copy()
        theta=(q[sel,1]-bend_start)/34.
        q[sel,0]=34*(1-np.cos(theta))+x*np.cos(theta)
        q[sel,1]=bend_start+34*np.sin(theta)-x*np.sin(theta)
        q[v[:,1]<=head_boundary]=v[v[:,1]<=head_boundary]
        return q
    def volume(v):
        t=v[envmesh.faces]
        return np.einsum('ij,ij->i',t[:,0],np.cross(t[:,1],t[:,2])).sum()/6
    k=brentq(lambda k:volume(warp(envmesh.vertices,k))-TARGET_VOLUME,.65,1.,xtol=1e-9)
    finalenv=envmesh.copy();finalenv.vertices=warp(envmesh.vertices,k)
    assert abs(finalenv.volume-TARGET_VOLUME)<.05
    solids=[]
    for name,m in parts.items():
        m.vertices=warp(m.vertices,k)
        solids.append(pack.solid(m))
    for i,m in enumerate(solids):
        for other in solids[:i]:assert abs((m^other).volume())<1e-5
    union=md.Manifold.batch_boolean(solids,md.OpType.Add)
    assert len([s for s in union.decompose() if s.volume()>.001])==1
    native.vertices=warp(native.vertices,k)
    # Check skull and plate-area vertices are exactly outside the deformation region.
    for objectname in ['rat-bone','rat-sclera1','rat-cornea1','rat-sclera2','rat-cornea2']:
        m=tm.load_mesh(SOURCE/f'inputs/{objectname}.stl');m.apply_transform(inv)
        assert np.array_equal(warp(m.vertices,k),m.vertices),objectname
    assert parts[pack.NAMES[1]].vertices[:,1].max()<head_boundary
    OUT.mkdir(parents=True,exist_ok=True);GEN.mkdir(parents=True,exist_ok=True)
    native.apply_transform(pose);native.export(GEN/'rat-body.stl')
    finalenv.export(GEN/'animal-envelope.ply')
    for i,m in enumerate(parts.values()):m.export(GEN/f'local-part-{i}.ply')
    final_nose,final_root=warp(np.array([nose,root]),k)
    measured_length=np.linalg.norm((final_root-final_nose)[1:])
    assert abs(measured_length-TARGET_LENGTH)<1e-6
    hull=tm.convex.convex_hull(np.vstack([m.vertices for m in parts.values()])).vertices
    choices=[]
    for deg in np.arange(-60,61,.5):
        a=np.deg2rad(deg);r=np.array([[np.cos(a),-np.sin(a),0],[np.sin(a),np.cos(a),0],[0,0,1]])
        choices.append((np.ptp(hull@r.T,axis=0)[:2].max(),deg))
    angle=np.deg2rad(min(choices)[1]);r=np.array([[np.cos(angle),-np.sin(angle),0],[np.sin(angle),np.cos(angle),0],[0,0,1]])
    for m in parts.values():m.vertices=m.vertices@r.T
    v=np.vstack([m.vertices for m in parts.values()]);lo=v.min(0);hi=v.max(0)
    shift=np.r_[[135.5,136]-(lo[:2]+hi[:2])/2,-lo[2]]
    for m in parts.values():m.apply_translation(shift)
    pack.OUT=OUT
    target=pack.package('rat',list(parts.values()))
    report=dict(units='millimeter',print_scale=1,body_length_mm=measured_length,
        animal_envelope_volume_cm3=finalenv.volume/1000,previous_straight_envelope_volume_cm3=envmesh.volume/1000,
        torso_transverse_factor=k,dimensions_mm=(hi-lo).tolist(),filename=target.name,sha256=pack.sha(target),
        local_to_bed_rotation=r.tolist(),bed_shift=shift.tolist(),source_sha256=record['sha256'],
        volume_scope='Closed skin plus eyes, including limbs and tail, excluding baseplate and slicer infill',
        reference_scope='367 ml sample median of five male Wistar rats; 225 mm chosen midpoint of 219 and 231 mm adult Long-Evans means')
    (OUT/'validation.json').write_text(json.dumps(report,indent=2))
    print(report,flush=True)
if __name__=='__main__':main()

