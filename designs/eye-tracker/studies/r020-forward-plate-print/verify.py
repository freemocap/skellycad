from pathlib import Path
import sys,json,zipfile
import xml.etree.ElementTree as ET
import trimesh as tm
import numpy as np
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'))
import package as pack
OUT=ROOT/'releases/eye-tracker/four-model-project/r020'
path=OUT/'Mouse-and-rat-four-models-U1.3mf'
records=[]
with zipfile.ZipFile(path) as z:
    assert z.testzip() is None
    cfg=ET.fromstring(z.read('Metadata/model_settings.config'))
    assert len(cfg.findall('object'))==4 and len(cfg.findall('plate'))==1
    assert len(cfg.findall('plate/model_instance'))==4
    for obj in cfg.findall('object'):
        assert [p.find("metadata[@key='extruder']").get('value') for p in obj.findall('part')]==['3','1','4','2']
    with z.open('3D/3dmodel.model') as f:
        for event,e in ET.iterparse(f,events=('start','end')):
            tag=e.tag.split('}')[-1]
            if event=='start':
                if tag=='model':assert e.get('unit')=='millimeter'
                if tag=='object':objid=e.get('id')
                if tag=='mesh':vertices=[];faces=[]
            else:
                if tag=='vertex':vertices.append([float(e.get(k)) for k in 'xyz'])
                elif tag=='triangle':faces.append([int(e.get(k)) for k in ('v1','v2','v3')])
                elif tag=='mesh':
                    m=tm.Trimesh(vertices,faces,process=False)
                    j,i=divmod(len(records),4)
                    expected=np.load(ROOT/f'generated/eye-tracker/body-registration/r020/rat-part-{i}.npz' if j==3 else ROOT/f'generated/eye-tracker/body-registration/r017/expected-{j}-{i}.npz')
                    assert np.array_equal(m.faces,expected['faces'])
                    delta=float(np.max(np.abs(m.vertices-expected['vertices'])))
                    assert delta<1e-9
                    records.append(dict(object_id=objid,triangles=len(faces),watertight=m.is_watertight,faces_exact=True,max_serialization_difference_mm=delta))
                e.clear()
assert len(records)==16
(OUT/'saved-project-check.json').write_text(json.dumps(dict(meshes=records,assembled_models=4,plates=1,units='millimeter',four_material_slots=True,sha256=pack.sha(path)),indent=2))
print('Saved project verified: 4 assemblies, 16 source-preserved material meshes, 1 plate, 4 slots, millimeters')
