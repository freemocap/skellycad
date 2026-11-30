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
GEN=ROOT/'generated/eye-tracker/body-registration/r012'
OUT=ROOT/'releases/eye-tracker/four-model-project/r012'
GEN.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)

def smoothstep(t):
    t=np.clip(t,0,1);return t*t*(3-2*t)

def main():
    parent=ROOT/'releases/eye-tracker/four-model-project/r011'
    old=json.loads((parent/'validation.json').read_text())
    path=parent/old['filename'];assert pack.sha(path)==old['sha256']
    groups=[];allparts=[]
    with zipfile.ZipFile(path) as z,z.open('3D/3dmodel.model') as f:
        for event,e in ET.iterparse(f,events=('start','end')):
            tag=e.tag.split('}')[-1]
            if event=='start' and tag=='mesh':vertices=[];faces=[]
            elif event=='end':
                if tag=='vertex':vertices.append([float(e.get(k)) for k in 'xyz'])
                elif tag=='triangle':faces.append([int(e.get(k)) for k in ('v1','v2','v3')])
                elif tag=='mesh':allparts.append(tm.Trimesh(vertices,faces,process=False))
                e.clear()
    assert len(allparts)==16
    groups=[allparts[i:i+4] for i in range(0,16,4)]
    original=[[m.copy() for m in g] for g in groups]
    # Increase black regions locally without moving the eyeball surfaces.
    for j in [0,2,3]:
        white=pack.solid(groups[j][2]);black=pack.solid(groups[j][3]);eye=white+black
        enlarged=black
        for part in groups[j][3].split():
            part.vertices=(part.vertices-part.centroid)*1.18+part.centroid
            enlarged=enlarged+pack.solid(part)
        newblack,newwhite=eye.split(enlarged)
        assert abs(((newwhite+newblack)-eye).volume())<1e-6
        groups[j][2]=pack.mesh(newwhite);groups[j][3]=pack.mesh(newblack)
    m=groups[0][0];v=m.vertices.copy()
    weights=smoothstep((v[:,1]-140.7)/2.5)*smoothstep((162-v[:,1])/5)
    weights*=1-smoothstep((v[:,2]-25.8)/2.0)
    # Freeze material interfaces at the existing plate and eye surfaces.
    contact=np.vstack([p.vertices for p in original[0][1:]])
    distance=cKDTree(contact).query(v)[0]
    weights*=smoothstep((distance-.28)/.7)
    lap=tm.smoothing.laplacian_calculation(m)
    q=v.copy()
    for _ in range(330):q+=.5*weights[:,None]*(lap@q-q)
    m.vertices=q
    body=pack.solid(m)
    body=body-pack.solid(groups[0][1])
    body=body-(pack.solid(original[0][2])+pack.solid(original[0][3]))
    groups[0][0]=pack.mesh(body)
    # Sample the existing skull against both assemblies, without moving it.
    r=json.loads((ROOT/'releases/eye-tracker/full-body/r004/mouse-validation.json').read_text())
    bone=tm.load_mesh(ROOT/'generated/eye-tracker/body-registration/r002/inputs/mouse-bone.stl')
    bone.vertices=bone.vertices@np.array(r['placement_rotation']).T+np.array(r['placement_shift'])
    bone.apply_translation(np.array(old['models'][0]['bounds_mm'][0])-np.array(r['bounds_mm'][0]))
    checks=[]
    for parts in [original[0],groups[0]]:
        combined=md.Manifold.batch_boolean([pack.solid(p) for p in parts],md.OpType.Add)
        outside=sum(len(combined.ray_cast(p,p+np.array([1000.,.013,.007])))%2==0 for p in bone.vertices)
        checks.append(outside)
    print('Skull vertices outside before/after',checks,flush=True)
    assert checks[1]<=checks[0],checks
    sources=old['sources']
    sources['revision']=dict(parent_sha256=old['sha256'],pupil_enlargement_factor=1.18,
        modified_pupil_models=['full mouse','mouse skull','rat skull'],mouse_skull_outside_before_after=checks,
        max_mouse_surface_vertex_move_mm=float(np.linalg.norm(q-v,axis=1).max()),
        face_operation='Localized fairing of muzzle and cheek, frozen eye/plate interfaces; no globe or plate movement')
    names=['Full mouse with base plate','Full rat with base plate','Mouse skull with jaw, eyes and base plate','Rat skull with jaw, eyes and base plate']
    locations=[(220,140),(8,70),(35,15),(95,15)]
    records=[]
    for j,parts in enumerate(groups):
        for i,m in enumerate(parts):m.export(GEN/f'candidate-{j}-{i}.ply')
    for j,(parts,name,xy) in enumerate(zip(groups,names,locations)):
        solids=[pack.solid(m) for m in parts]
        for i,s in enumerate(solids):
            for k,other in enumerate(solids[:i]):assert abs((s^other).volume())<1e-4,(j,i,k,(s^other).volume())
        union=md.Manifold.batch_boolean(solids,md.OpType.Add)
        volumes=sorted([c.volume() for c in union.decompose()],reverse=True)
        assert len([v for v in volumes if v>.001])==1,(name,volumes)
        vs=np.vstack([m.vertices for m in parts]);lo=vs.min(0)
        shift=np.zeros(3)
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
