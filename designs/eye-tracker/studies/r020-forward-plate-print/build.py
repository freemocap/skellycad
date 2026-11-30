from pathlib import Path
import sys,json,numpy as np,trimesh as tm,manifold3d as md,hashlib,zipfile,re,io
R=Path(__file__).resolve().parents[4];G=R/'generated/eye-tracker/body-registration/r020';O=R/'releases/eye-tracker/four-model-project/r020'
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'));import package as p
source=R/'releases/eye-tracker/four-model-project/r018/Mouse-and-rat-four-models-U1.3mf';assert p.sha(source)=='134db05d7d4e0caa6e0db0ba562fb0db0eac4954641687a479785bddd56bf6a1'
parts=[]
for i in range(4):
 d=np.load(G.parent/f'r017/expected-3-{i}.npz');parts.append(tm.Trimesh(d['vertices'],d['faces'],process=False))
rawroot=O/'sources'
rawfile=rawroot/'skull-print-world.stl';assert p.sha(rawfile)=='12429e5d683ceba5eb8550ccb70c1abd8108ef05a1da103d1604c326fcb15e6d'
audit=json.loads((rawroot/'anatomy-validation.json').read_text());parent=json.loads((R/'releases/eye-tracker/four-model-project/r017/validation.json').read_text())
shift=np.array(audit['common_print_translation_mm'])+np.array(parent['models'][3]['common_translation_mm'])
raw=tm.load_mesh(rawfile);raw.apply_translation(shift)
delta=np.array(json.loads((R/'designs/eye-tracker/rat/variants/binocular/history/r039-forward-mount/recipe.json').read_text())['forward_mount']['translation_world_mm'])
bone,plate,yellow,black=[p.solid(m) for m in parts];newplate=plate.translate(delta)
# Restore only the old plate's socket from the hash-pinned pre-cut EB02 skull.
patch=p.solid(raw)^plate
assert abs((patch^(yellow+black)).volume())<.001
newbone=(bone+patch)-newplate
parts[0]=p.mesh(newbone);parts[1].apply_translation(delta)
solids=[newbone,newplate,yellow,black]
assert parts[0].is_watertight and len(parts[2].split())==1
for i,a in enumerate(solids):
 assert a.status()==md.Error.NoError
 for b in solids[:i]:assert abs((a^b).volume())<.01
changed=(newbone-bone)+(bone-newbone)
outside=(changed-(plate+newplate)).volume();print("outside",outside,flush=True);assert abs(outside)<.001
assert abs((newbone^patch).volume()-(patch-newplate-yellow-black).volume())<.01
# Eye beam/core region remains outside both plate edits.
centers=np.array(audit['bridge_endpoints_world_mm'])+shift
beamcheck=p.solid(tm.creation.cylinder(radius=1.6875,segment=centers,sections=96))
assert abs((changed^beamcheck).volume())<.001
for i,m in enumerate(parts):np.savez_compressed(G/f'rat-part-{i}.npz',vertices=m.vertices,faces=m.faces)
with zipfile.ZipFile(source) as z:data={n:z.read(n) for n in z.namelist()}
old=data['3D/3dmodel.model'];new=old
for objid,m in [(31,parts[0]),(32,parts[1])]:
 b=io.StringIO();b.write('<mesh><vertices>');np.savetxt(b,m.vertices,fmt='<vertex x="%.12f" y="%.12f" z="%.12f"/>');b.write('</vertices><triangles>');np.savetxt(b,m.faces,fmt='<triangle v1="%d" v2="%d" v3="%d"/>');b.write('</triangles></mesh>')
 pat=rb'(<object id="'+str(objid).encode()+rb'"[^>]*>)(<mesh>.*?</mesh>)'
 match=re.search(pat,new,re.S);assert match;new=new[:match.start(2)]+b.getvalue().encode()+new[match.end(2):]
def omit(b):
 for id in [31,32]:b=re.sub(rb'(<object id="'+str(id).encode()+rb'"[^>]*>)(<mesh>.*?</mesh>)',rb'\1',b,flags=re.S)
 return b
assert omit(old)==omit(new)
data['3D/3dmodel.model']=new;target=O/'Mouse-and-rat-four-models-U1.3mf'
with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for n,b in data.items():z.writestr(n,b)
with zipfile.ZipFile(target) as z:assert z.testzip() is None
report=dict(filename=target.name,sha256=p.sha(target),parent_sha256=p.sha(source),units='millimeter',scale=1,plate_translation_mm=delta.tolist(),old_seat_source_sha256=p.sha(rawfile),world_to_project_translation_mm=shift.tolist(),restored_old_seat_mm3=patch.volume(),changes_outside_old_and_new_plate_mm3=outside,beam_change_volume_mm3=(changed^beamcheck).volume(),yellow_core_and_black_pupils_byte_identical=True,other_three_models_byte_identical=True,filament_metadata_byte_identical=True,slot_mapping={'1':'red baseplate','2':'black pupil','3':'white body/skull/outerbeam','4':'yellow sclera/core'},watertight=[m.is_watertight for m in parts],yellow_core_components=len(parts[2].split()),sliced=False,physical_print_verified=False)
(O/'validation.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))


