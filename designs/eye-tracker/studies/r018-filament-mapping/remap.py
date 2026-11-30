from pathlib import Path
import zipfile,json,hashlib,re,xml.etree.ElementTree as E
R=Path(__file__).resolve().parents[4];O=R/'releases/eye-tracker/four-model-project/r018'
src=O.parent/'r017/Mouse-and-rat-four-models-U1.3mf'
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(src.read_bytes())=='68535cfbb852b577311e923509c5a0287f1f4ae9fa9c189d69ad5a6045c165d2'
with zipfile.ZipFile(src) as z:data={n:z.read(n) for n in z.namelist()}
old=data['3D/3dmodel.model'];cfg=E.fromstring(data['Metadata/model_settings.config'])
names=['White body / skull and beam','Red base plate','Yellow sclera and continuous eye core','Black pupils'];slots=[3,1,4,2]
for obj in cfg.findall('object'):
 for i,part in enumerate(obj.findall('part')):
  part.find("metadata[@key='extruder']").set('value',str(slots[i]))
  part.find("metadata[@key='name']").set('value',names[i])
data['Metadata/model_settings.config']=E.tostring(cfg)
settings=json.loads(data['Metadata/project_settings.config']);settings['filament_colour']=['#D53532','#111111','#FFFFFF','#F5C928'];data['Metadata/project_settings.config']=json.dumps(settings).encode()
materials='<basematerials id="99">'+''.join(f'<base name="{name}" displaycolor="{color}FF"/>' for name,color in zip(names,['#FFFFFF','#D53532','#F5C928','#111111']))+'</basematerials>'
data['3D/3dmodel.model']=re.sub(rb'<basematerials\b.*?</basematerials>',materials.encode(),old,count=1,flags=re.S)
# Remove only the material declaration to prove all geometry/placements are byte-identical.
strip=lambda b:re.sub(rb'<basematerials\b.*?</basematerials>',b'',b,count=1,flags=re.S)
assert strip(old)==strip(data['3D/3dmodel.model'])
target=O/'Mouse-and-rat-four-models-U1.3mf'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for n,b in data.items():z.writestr(n,b)
with zipfile.ZipFile(target) as z:
 assert z.testzip() is None
 check=E.fromstring(z.read('Metadata/model_settings.config'))
 assert len(check.findall('object'))==4
 assert all([int(p.find("metadata[@key='extruder']").get('value')) for p in o.findall('part')]==slots for o in check.findall('object'))
 assert strip(z.read('3D/3dmodel.model'))==strip(old)
report=dict(parent_sha256=sha(src.read_bytes()),sha256=sha(target.read_bytes()),geometry_and_placement_byte_identical=True,parts_verified=16,part_slots=slots,filament_slots={'1':'red','2':'black','3':'white','4':'yellow'},profiles=settings['filament_settings_id'],units='millimeter',scale=1,eb02_complete_matched_parts_preserved=True,sliced=False)
(O/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
