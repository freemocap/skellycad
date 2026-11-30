from pathlib import Path
import re,zipfile,hashlib,json,numpy as np,io
R=Path(__file__).resolve().parents[4];G=R/'generated/eye-tracker/body-registration/r019';O=R/'releases/eye-tracker/four-model-project/r019'
p=R/'releases/eye-tracker/four-model-project/r018/Mouse-and-rat-four-models-U1.3mf';sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(p.read_bytes())=='134db05d7d4e0caa6e0db0ba562fb0db0eac4954641687a479785bddd56bf6a1'
with zipfile.ZipFile(p) as z:data={n:z.read(n) for n in z.namelist()}
old=data['3D/3dmodel.model'];pat=rb'(<object id="32"[^>]*><mesh><vertices>)(.*?)(</vertices>)';match=re.search(pat,old,re.S);assert match
moved=np.load(G/'moved-plate.npz');buf=io.StringIO();np.savetxt(buf,moved['vertices'],fmt='<vertex x="%.12f" y="%.12f" z="%.12f"/>')
new=old[:match.start(2)]+buf.getvalue().encode()+old[match.end(2):];assert re.sub(pat,rb'\1\3',old,flags=re.S)==re.sub(pat,rb'\1\3',new,flags=re.S)
data['3D/3dmodel.model']=new;target=O/'Mouse-and-rat-forward-plate-review-U1.3mf'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for n,b in data.items():z.writestr(n,b)
with zipfile.ZipFile(target) as z:assert z.testzip() is None
report=dict(parent_sha256=sha(p.read_bytes()),sha256=sha(target.read_bytes()),changed_object_id=32,translation_mm=[9,0,-.7201341071587359],other_15_meshes_and_plate_faces_byte_identical=True,units='millimeter',scale=1,filament_slots={'1':'red plate','2':'black pupils','3':'white skull/body','4':'yellow sclera/core'},geometry_status='Position review: plate moved only; existing skull seat preserved, new plate overlap not Boolean-partitioned',sliced=False,tracker_preview_source=json.loads((G/'tracker-extraction.json').read_text())['sha256'])
(O/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
