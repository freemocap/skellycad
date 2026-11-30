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
GEN=ROOT/'generated/eye-tracker/body-registration/r013'
OUT=ROOT/'releases/eye-tracker/four-model-project/r013'
GEN.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)

def load16(path):
    parts=[]
    with zipfile.ZipFile(path) as z,z.open('3D/3dmodel.model') as f:
        for event,e in ET.iterparse(f,events=('start','end')):
            tag=e.tag.split('}')[-1]
            if event=='start' and tag=='mesh':vertices=[];faces=[]
            elif event=='end':
                if tag=='vertex':vertices.append([float(e.get(k)) for k in 'xyz'])
                elif tag=='triangle':faces.append([int(e.get(k)) for k in ('v1','v2','v3')])
                elif tag=='mesh':parts.append(tm.Trimesh(vertices,faces,process=False))
                e.clear()
    return parts

def exact(name):
    data=np.load(GEN/(name+'.npz'))
    return tm.Trimesh(data['vertices'],data['faces'],process=False)

def main():
    oldpath=ROOT/'releases/eye-tracker/four-model-project/r012'
    parent=json.loads((oldpath/'validation.json').read_text())
    assert pack.sha(oldpath/parent['filename'])==parent['sha256']
    meshes=load16(oldpath/parent['filename'])
    fullmouse,fullrat=meshes[:4],meshes[4:8]
    msource=pack.TEMPLATE
    manifest=json.loads((ROOT/'designs/eye-tracker/mouse/variants/monocular/history/print-layouts/r023-print/print-pack.json').read_text())
    assert pack.sha(msource)==manifest['files']['anatomy/MOUSE-R23-Snapmaker-U1.3mf']
    raw=load16(msource);mouse=[raw[i] for i in [0,3,1,2]]
    extraction=json.loads((GEN/'extraction.json').read_text())
    assert pack.sha(Path(extraction['checkpoint']))==extraction['checkpoint_sha256']
    skull=exact('ExistingSkull')
    white=tm.util.concatenate([exact('LeftSclera'),exact('RightSclera')])
    black=tm.util.concatenate([exact('LeftCornea'),exact('RightCornea')])
    plate=tm.load_mesh(ROOT/'generated/eye-tracker/body-registration/r002/inputs/rat-plate.stl',process=False)
    rat=[skull,plate,white,black]
    groups=[fullmouse,fullrat,mouse,rat]
    sources=dict(parent_project_sha256=parent['sha256'],mouse_skull_project=str(msource),mouse_skull_sha256=pack.sha(msource),
        rat_registered_checkpoint=extraction,rat_plate_source='R43 original base plate, retained in r002 inputs',
        restored_original_registered_eyes=True,rat_skull_rebuilt=False,rat_skull_solidified=False,
        new_connections_added=False,rat_registered_anatomy_watertight=False,
        limitation='Exact reference skull has open surfaces and disconnected anatomy; no repair or supports fused into anatomy')
    names=['Full mouse with base plate','Full rat with base plate','Mouse skull with jaw, eyes and base plate','Rat skull with jaw, eyes and base plate']
    locations=[(220,140),(8,70),(35,15),(95,15)]
    records=[]
    for j,(parts,name,xy) in enumerate(zip(groups,names,locations)):
        # Source anatomy is preserved even when non-watertight; do not repair it.
        original=[m.copy() for m in parts]
        vs=np.vstack([m.vertices for m in parts]);lo=vs.min(0)
        shift=np.r_[xy,0]-lo
        for i,m in enumerate(parts):
            m.apply_translation(shift);m.export(GEN/f'model-{j}-part-{i}.ply')
        vs=np.vstack([m.vertices for m in parts]);bounds=np.array([vs.min(0),vs.max(0)])
        assert np.all(bounds[0,:2]>=[.5,1]) and np.all(bounds[1,:2]<=[270.5,271])
        for i,m in enumerate(parts):
            assert np.array_equal(m.faces,original[i].faces)
            assert np.max(np.abs(m.vertices-original[i].vertices-shift))<1e-9
            np.savez_compressed(GEN/f'expected-{j}-{i}.npz',vertices=m.vertices,faces=m.faces)
        records.append(dict(name=name,bounds_mm=bounds.tolist(),dimensions_mm=np.ptp(vs,axis=0).tolist(),
            common_translation_mm=shift.tolist(),triangles_unchanged=True,
            per_part_watertight=[m.is_watertight for m in parts]))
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
