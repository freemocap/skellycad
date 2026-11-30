from pathlib import Path
import sys,json,numpy as np,trimesh as tm
from PIL import Image,ImageDraw
R=Path(__file__).resolve().parents[4];G=R/'generated/eye-tracker/body-registration/r019';O=R/'releases/eye-tracker/four-model-project/r019'
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r007-rat-face'));import render
from render import panel,font
parts=[]
for i in range(4):
 d=np.load(G/'moved-plate.npz' if i==1 else G.parent/f'r017/expected-3-{i}.npz');parts.append(tm.Trimesh(d['vertices'],d['faces'],process=False))
colors=['#FFFFFF','#D53532','#F5C928','#111111'];shift=np.load(G/'tracker-translation.npy');records=json.loads((G/'tracker-extraction.json').read_text())
for o in records['objects']:
 if o['name']=='Baseplate':continue
 d=np.load(G/'tracker'/(o['name']+'.npz'));m=tm.Trimesh(d['vertices'],d['faces'],process=False);m.apply_translation(shift);parts.append(m);colors.append('#'+''.join(f'{int(round(c*255)):02x}' for c in o['color']))
render.pack.COLORS=colors
im=Image.new('RGB',(1700,1100),'#f7f7f3');d=ImageDraw.Draw(im)
v=np.array([1.,-.8,.4]);v/=np.linalg.norm(v);right=np.cross([0,0,1],v);right/=np.linalg.norm(right);up=np.cross(v,right)
im.paste(panel(parts,[right,up,v],(1000,950)),(0,95))
im.paste(panel(parts,[[1,0,0],[0,0,1],[0,-1,0]],(690,650)),(1000,230))
d.text((25,18),'Filled EB02 skull + complete saved R43 eye tracker',font=font(34),fill='#263644')
d.text((25,65),'Red plate at the saved forward position: +9.000 mm toward nose, -0.720134 mm down',font=font(25),fill='#263644')
d.text((1060,180),'Side view / nose points right',font=font(24),fill='#263644')
d.text((25,1050),'Actual meshes: cameras, holders, clips, ribbons and carrier. Skull beam / continuous yellow core preserved.',font=font(23),fill='#263644')
im.save(O/'with-eye-tracker.png')
