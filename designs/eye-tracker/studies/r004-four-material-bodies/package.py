"""Partition the fitted animal into four printable volumes and package in the U1 profile."""
from pathlib import Path
import hashlib
import io
import json
import sys
import zipfile
import xml.etree.ElementTree as ET
import numpy as np
import trimesh as tm
import manifold3d as md

STUDY=Path(__file__).resolve().parent
ROOT=STUDY.parents[3]
sys.path.insert(0,str(STUDY.parent/'r002-adult-body-fit'))
from fit import eye_frames, REC
GEN=ROOT/'generated/eye-tracker/body-registration'
OUT=ROOT/'releases/eye-tracker/full-body/r004'
TEMPLATE=ROOT/'releases/eye-tracker/mouse/monocular/r023/anatomy/MOUSE-R23-Snapmaker-U1.3mf'
NAMES=['Body and skin','Base plate','White eyes','Pupils']
COLORS=['#909399','#D53532','#FFFFFF','#111111']
CORE='http://schemas.microsoft.com/3dmanufacturing/core/2015/02'

def solid(mesh):
    m=md.Manifold(md.Mesh64(mesh.vertices,np.asarray(mesh.faces,dtype=np.uint64)))
    assert m.status()==md.Error.NoError and m.volume()>0
    return m

def mesh(s):
    m=s.to_mesh64()
    return tm.Trimesh(np.array(m.vert_properties[:,:3]),np.array(m.tri_verts),process=False)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def package(sp,parts):
    with zipfile.ZipFile(TEMPLATE) as z:
        data={n:z.read(n) for n in z.namelist() if n!='3D/3dmodel.model'}
    cfg=ET.fromstring(data['Metadata/model_settings.config'])
    cfg.find('object/metadata').set('value',sp.title()+' - four material full animal')
    for i,p in enumerate(cfg.findall('object/part')):
        p.find("metadata[@key='name']").set('value',NAMES[i])
        p.find("metadata[@key='extruder']").set('value',str(i+1))
    data['Metadata/model_settings.config']=ET.tostring(cfg)
    settings=json.loads(data['Metadata/project_settings.config'])
    settings.update(filament_colour=COLORS,brim_type='no_brim' if sp=='rat' else 'auto_brim')
    data['Metadata/project_settings.config']=json.dumps(settings).encode()
    target=OUT/f'{sp}-four-material-U1.3mf'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for n,b in data.items():z.writestr(n,b)
        with z.open('3D/3dmodel.model','w') as model:
            def emit(s):model.write(s.encode())
            emit(f'<model xmlns="{CORE}" unit="millimeter"><resources><basematerials id="10">')
            for name,col in zip(NAMES,COLORS):emit(f'<base name="{name}" displaycolor="{col}FF"/>')
            emit('</basematerials>')
            for i,(name,m) in enumerate(zip(NAMES,parts),1):
                emit(f'<object id="{i}" type="model" name="{name}" pid="10" pindex="{i-1}"><mesh><vertices>')
                np.savetxt(model,m.vertices,fmt='<vertex x="%.12f" y="%.12f" z="%.12f"/>')
                emit('</vertices><triangles>')
                np.savetxt(model,m.faces,fmt='<triangle v1="%d" v2="%d" v3="%d"/>')
                emit('</triangles></mesh></object>')
            emit('<object id="5" type="model"><components>')
            for i in range(1,5):emit(f'<component objectid="{i}"/>')
            emit('</components></object></resources><build><item objectid="5"/></build></model>')
    return target

def run(sp):
    idx=3 if sp=='mouse' else 2
    previous=GEN/'r002'
    records=STUDY.parent/'r002-adult-body-fit'
    for variant,sel in ([('monocular','active')] if sp=='mouse' else [('monocular','active'),('binocular','review')]):
        d=json.loads((ROOT/f'designs/eye-tracker/{sp}/variants/{variant}/{sel}-model.json').read_text())
        assert sha(ROOT/d['native_checkpoint'])==d['native_sha256']
    src=previous/'mouse-adult-fit.FCStd' if sp=='mouse' else GEN/'r003/rat-adult-fit-raised-plate.FCStd'
    expected='08a53dfeeff9d0013aab19b298c044e99b8a91b3526efb197e650394b9cd2463' if sp=='mouse' else json.loads((STUDY.parent/'r003-rat-skin-clearance/clearance.json').read_text())['native_sha256']
    assert sha(src)==expected
    source_body=previous/f'{sp}-body.stl'
    assert sha(source_body)==json.loads((records/f'{sp}-validation.json').read_text())['mesh_sha256']
    body=solid(tm.load_mesh(source_body))
    platefile=previous/'inputs/mouse-plate.stl' if sp=='mouse' else GEN/'r003/plate.stl'
    plate=solid(tm.load_mesh(platefile))
    white=[];black=[]
    rad=.55 if sp=='mouse' else 1.
    for j,(c,a) in enumerate(eye_frames(sp)):
        q=(2-j if sp=='mouse' else j+1)
        # A continuous exterior through the measured sclera and cornea vertices avoids their internal seam.
        v=np.vstack([tm.load_mesh(previous/f'inputs/{sp}-{k}{q}.stl').vertices for k in ['sclera','cornea']])
        globe=solid(tm.convex.convex_hull(v))
        cyl=tm.creation.cylinder(radius=rad,height=8,sections=64)
        cyl.apply_transform(tm.geometry.align_vectors([0,0,1],a))
        cyl.apply_translation(c+a*4)
        pupil,sclera=globe.split(solid(cyl))
        white.append(sclera);black.append(pupil)
        body=body-globe
    body=body-plate
    parts=[body,plate,white[0]+white[1],black[0]+black[1]]
    for i,p in enumerate(parts):
        assert p.status()==md.Error.NoError and p.volume()>0
        assert all(abs((p^earlier).volume())<1e-5 for earlier in parts[:i])
    combined=md.Manifold.batch_boolean(parts,md.OpType.Add)
    assert len([s for s in combined.decompose() if s.volume()>.001])==1
    components=[mesh(p) for p in parts]
    for m in components:assert m.is_watertight and m.is_winding_consistent
    pose=np.array(REC[idx]['fit']['matrix_source_to_checkpoint_mm'])[:3,:3]/REC[idx]['fit']['mm_per_source_unit']
    t=np.deg2rad(45 if sp=='rat' else 0)
    R=np.array([[np.cos(t),-np.sin(t),0],[np.sin(t),np.cos(t),0],[0,0,1]])@pose.T
    assert np.allclose(R@R.T,np.eye(3)) and np.isclose(np.linalg.det(R),1)
    for m in components:m.vertices=m.vertices@R.T
    vertices=np.vstack([m.vertices for m in components]);lo=vertices.min(0);hi=vertices.max(0)
    shift=np.r_[[135.5,136]-(lo[:2]+hi[:2])/2,-lo[2]]
    for m in components:m.apply_translation(shift)
    assert np.all(lo[:2]+shift[:2]>=[.5,1]) and np.all(hi[:2]+shift[:2]<=[270.5,271])
    OUT.mkdir(parents=True,exist_ok=True)
    cache=GEN/'r004'/sp;cache.mkdir(parents=True,exist_ok=True)
    for i,m in enumerate(components):m.export(cache/f'part-{i}.ply')
    path=package(sp,components)
    with zipfile.ZipFile(path) as z:assert z.testzip() is None
    r=dict(native_checkpoint=str(src.relative_to(ROOT)),source_sha256=expected,units='millimeter',scale=1,
        bounds_mm=(np.array([lo,hi])+shift).tolist(),dimensions_mm=(hi-lo).tolist(),pupil_diameter_mm=rad*2,
        placement_rotation=R.tolist(),placement_shift=shift.tolist(),part_volumes_mm3=[p.volume() for p in parts],
        pairwise_volume_overlap_below_mm3=1e-5,joined_positive_volume_components=1,filename=path.name,sha256=sha(path))
    (OUT/f'{sp}-validation.json').write_text(json.dumps(r,indent=2))
    print(sp,r,flush=True)

if __name__=='__main__':
    for sp in sys.argv[1:] or ['mouse','rat']:run(sp)
