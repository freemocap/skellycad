from pathlib import Path
import sys,json,zipfile,copy
import xml.etree.ElementTree as ET
import numpy as np
import trimesh as tm
import manifold3d as md
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'))
import package as pack
from verify_preview import read_parts
GEN=ROOT/'generated/eye-tracker/body-registration/r011'
OUT=ROOT/'releases/eye-tracker/four-model-project/r011'
GEN.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)

def rod(a,b,r=.8):
    direction=b-a;length=np.linalg.norm(direction);unit=direction/length
    m=tm.creation.cylinder(radius=r,height=length+1.2,sections=32)
    m.apply_transform(tm.geometry.align_vectors([0,0,1],unit));m.apply_translation((a+b)/2)
    return pack.solid(m)

def main():
    for sp,variant,selection in [('mouse','monocular','active'),('rat','binocular','review')]:
        record=json.loads((ROOT/f'designs/eye-tracker/{sp}/variants/{variant}/{selection}-model.json').read_text())
        assert pack.sha(ROOT/record['native_checkpoint'])==record['native_sha256']
    sources={}
    full=[]
    for sp,rev in [('mouse','r004'),('rat','r009')]:
        path=ROOT/f'releases/eye-tracker/full-body/{rev}/{sp}-four-material-U1.3mf'
        val=json.loads((path.parent/(sp+'-validation.json' if sp=='mouse' else 'validation.json')).read_text())
        assert pack.sha(path)==val['sha256'];sources[sp+'_body']=dict(path=str(path),sha256=pack.sha(path))
        full.append(list(read_parts(path).values()))
    mousepath=pack.TEMPLATE
    raw=list(read_parts(mousepath).values());mouse=[raw[i] for i in [0,3,1,2]]
    sources['mouse_skull']=dict(path=str(mousepath),sha256=pack.sha(mousepath),scope='R23 connected jaw and eye bridge retained; material slots remapped')
    # Reference skull rigidly aligned exactly as in the requested R010 rat overlay.
    rr=json.loads((ROOT/'releases/eye-tracker/full-body/r009/validation.json').read_text())
    rec=pack.REC[2]['fit'];pose=np.array(rec['matrix_source_to_checkpoint_mm']);pose[:3,:3]/=rec['mm_per_source_unit']
    source=ROOT/'generated/eye-tracker/body-registration/r002/inputs/rat-bone.stl'
    bone=tm.load_mesh(source);bone.apply_translation(rr['skull_reference_translation_world_mm']);bone.apply_transform(np.linalg.inv(pose))
    # Seal source scan gaps in a separate print derivative, retaining jaw geometry.
    pitch=.14
    vox=bone.voxelized(pitch)
    mask=np.pad(vox.matrix,3)
    mask=ndi.binary_closing(mask,iterations=1)|mask
    mask=ndi.binary_fill_holes(mask)
    field=ndi.gaussian_filter(mask.astype('f4'),.45)
    verts,faces,_,_=marching_cubes(field,.5,spacing=(pitch,)*3)
    repaired=tm.Trimesh(verts+vox.transform[:3,3]-3*pitch,faces,process=True)
    if repaired.volume<0:repaired.invert()
    components=sorted(repaired.split(),key=lambda c:c.volume,reverse=True)
    kept=[c for c in components if c.volume>=1]
    assert len(kept)>=1
    solid=pack.solid(kept[0]);bridges=[]
    for component in kept[1:]:
        current=pack.mesh(solid);dist,idx=cKDTree(current.vertices).query(component.vertices)
        j=dist.argmin();a=component.vertices[j];b=current.vertices[idx[j]]
        connector=rod(a,b)
        solid=solid+pack.solid(component)+connector
        bridges.append(dict(endpoints_mm=[a.tolist(),b.tolist()],diameter_mm=1.6,gap_mm=float(dist[j])))
    ratparts=[tm.load_mesh(ROOT/f'generated/eye-tracker/body-registration/r009/local-part-{i}.ply') for i in range(4)]
    centers=[np.array(e['center_mm']) for e in rr['eyes']]
    solid=solid+rod(centers[0],centers[1],1.125)
    plate,white,black=[pack.solid(m) for m in ratparts[1:]]
    # Connect plate if the original stock is not engaged with the repaired skull.
    plate_overlap=(solid^plate).volume()
    if plate_overlap<.01:
        current=pack.mesh(solid);dist,idx=cKDTree(current.vertices).query(ratparts[1].vertices)
        j=dist.argmin();a=ratparts[1].vertices[j];b=current.vertices[idx[j]]
        solid=solid+rod(a,b,1.1)
        bridges.append(dict(kind='plate stock attachment',endpoints_mm=[a.tolist(),b.tolist()],diameter_mm=2.2,gap_mm=float(dist[j])))
    gray=solid-plate-white-black
    rat=[pack.mesh(s) for s in [gray,plate,white,black]]
    sources['rat_skull']=dict(path=str(source),sha256=pack.sha(source),voxel_pitch_mm=pitch,
        retained_components=len(kept),discarded_sub_mm3_components=len(components)-len(kept),
        connections=bridges,eye_bridge_diameter_mm=2.25,registration='R010 provisional translated skull with R009 sculpt-fitted eyes and plate')
    groups=[full[0],full[1],mouse,rat]
    names=['Full mouse with base plate','Full rat with base plate','Mouse skull with jaw, eyes and base plate','Rat skull with jaw, eyes and base plate']
    locations=[(220,140),(8,70),(35,15),(95,15)]
    records=[]
    for j,(parts,name,xy) in enumerate(zip(groups,names,locations)):
        solids=[pack.solid(m) for m in parts]
        for i,s in enumerate(solids):
            for other in solids[:i]:assert abs((s^other).volume())<1e-4,(j,i)
        union=md.Manifold.batch_boolean(solids,md.OpType.Add)
        volumes=sorted([c.volume() for c in union.decompose()],reverse=True)
        assert len([v for v in volumes if v>.001])==1,(name,volumes)
        vs=np.vstack([m.vertices for m in parts]);lo=vs.min(0)
        shift=np.r_[xy,0]-lo
        for i,m in enumerate(parts):
            m.apply_translation(shift);m.export(GEN/f'model-{j}-part-{i}.ply')
        vs=np.vstack([m.vertices for m in parts]);bounds=np.array([vs.min(0),vs.max(0)])
        assert np.all(bounds[0,:2]>=[.5,1]) and np.all(bounds[1,:2]<=[270.5,271])
        records.append(dict(name=name,bounds_mm=bounds.tolist(),dimensions_mm=np.ptp(vs,axis=0).tolist(),material_overlap_below_mm3=1e-4,connected_components=1))
    for i,a in enumerate(records):
        for b in records[:i]:
            aa=np.array(a['bounds_mm']);bb=np.array(b['bounds_mm'])
            assert np.any((aa[0,:2]-bb[1,:2]>=5)|(bb[0,:2]-aa[1,:2]>=5))
    with zipfile.ZipFile(pack.TEMPLATE) as z:data={n:z.read(n) for n in z.namelist() if n!='3D/3dmodel.model'}
    cfg=ET.Element('config');platecfg=ET.Element('plate');ET.SubElement(platecfg,'metadata',key='plater_id',value='1')
    for j,name in enumerate(names):
        objid=j*10+5;obj=ET.SubElement(cfg,'object',id=str(objid));ET.SubElement(obj,'metadata',key='name',value=name)
        for i,partname in enumerate(['Body / skull and jaw','Base plate','White eyes','Black pupils']):
            part=ET.SubElement(obj,'part',id=str(j*10+i+1),subtype='normal_part')
            for key,value in [('name',partname),('extruder',str(i+1)),('matrix','1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1')]:ET.SubElement(part,'metadata',key=key,value=value)
        instance=ET.SubElement(platecfg,'model_instance')
        for key,value in [('object_id',str(objid)),('instance_id','0'),('identify_id',str(j+1))]:ET.SubElement(instance,'metadata',key=key,value=value)
    cfg.append(platecfg);data['Metadata/model_settings.config']=ET.tostring(cfg)
    settings=json.loads(data['Metadata/project_settings.config']);settings['filament_colour']=pack.COLORS
    settings['enable_support']='1';settings['brim_type']='auto_brim'
    data['Metadata/project_settings.config']=json.dumps(settings).encode()
    target=OUT/'Mouse-and-rat-four-models-U1.3mf'
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
        for n,b in data.items():z.writestr(n,b)
        with z.open('3D/3dmodel.model','w') as f:
            def emit(s):f.write(s.encode())
            emit(f'<model xmlns="{pack.CORE}" unit="millimeter"><resources><basematerials id="99">')
            for name,col in zip(['Body or skull','Base plate','White eyes','Pupils'],pack.COLORS):emit(f'<base name="{name}" displaycolor="{col}FF"/>')
            emit('</basematerials>')
            for j,parts in enumerate(groups):
                for i,m in enumerate(parts):
                    emit(f'<object id="{j*10+i+1}" type="model" pid="99" pindex="{i}"><mesh><vertices>')
                    np.savetxt(f,m.vertices,fmt='<vertex x="%.12f" y="%.12f" z="%.12f"/>');emit('</vertices><triangles>')
                    np.savetxt(f,m.faces,fmt='<triangle v1="%d" v2="%d" v3="%d"/>');emit('</triangles></mesh></object>')
                emit(f'<object id="{j*10+5}" type="model" name="{names[j]}"><components>')
                for i in range(4):emit(f'<component objectid="{j*10+i+1}"/>')
                emit('</components></object>')
            emit('</resources><build>')
            for j in range(4):emit(f'<item objectid="{j*10+5}"/>')
            emit('</build></model>')
    with zipfile.ZipFile(target) as z:assert z.testzip() is None
    report=dict(units='millimeter',scale=1,printer='Snapmaker U1 0.4mm',plates=1,models=records,sources=sources,
        colors=pack.COLORS,filename=target.name,sha256=pack.sha(target),sliced=False,physical_print_verified=False)
    (OUT/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2),flush=True)
if __name__=='__main__':main()
