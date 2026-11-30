from pathlib import Path
import sys,json,hashlib,numpy as np,trimesh as tm
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[4];sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r007-rat-face'))
from render import panel,font
import render
render.pack.COLORS=['#FFFFFF','#D53532','#F5C928','#111111']
p=R/'releases/eye-tracker/four-model-project/r018/Mouse-and-rat-four-models-U1.3mf'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='134db05d7d4e0caa6e0db0ba562fb0db0eac4954641687a479785bddd56bf6a1'
parts=[]
for i in range(4):
 d=np.load(R/f'generated/eye-tracker/body-registration/r017/expected-3-{i}.npz');parts.append(tm.Trimesh(d['vertices'],d['faces'],process=False))
delta=np.array(json.loads((R/'designs/eye-tracker/rat/variants/binocular/history/r039-forward-mount/recipe.json').read_text())['forward_mount']['translation_world_mm'])
new=[m.copy() for m in parts];new[1].apply_translation(delta)
axes=np.array([[1,0,0],[0,0,1],[0,-1,0]])
v=np.vstack([m.vertices@axes.T for m in parts+new]);bounds=(v.min(0),v.max(0))
im=Image.new('RGB',(1600,850),'#f7f7f3');d=ImageDraw.Draw(im)
for x,ms,title in [(0,parts,'CURRENT: filled EB02 skull'),(800,new,'SAVED FORWARD POSITION: same filled EB02 skull')]:
 im.paste(panel(ms,axes,(790,650),bounds),(x,110));d.text((x+20,80),title,font=font(23),fill='#263644')
d.text((20,18),'Actual mesh comparison | nose points right | matched beam and eye core retained',font=font(28),fill='#263644')
d.text((20,775),'Only red plate moves: +9.000 mm toward nose; -0.720134 mm vertically',font=font(28),fill='#263644')
d.text((20,815),'Same scale and camera in both panels. Source: R018 / RAT-R32-EB02; pose: saved R39.',font=font(22),fill='#263644')
im.save(R/'releases/eye-tracker/four-model-project/r019/plate-position-comparison.png')
np.savez_compressed(R/'generated/eye-tracker/body-registration/r019/moved-plate.npz',vertices=new[1].vertices,faces=new[1].faces)
