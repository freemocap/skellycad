from pathlib import Path
import sys
import numpy as np
import trimesh as tm
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r007-rat-face'))
from render import panel,font
import render
render.pack.COLORS=['#FFFFFF','#D53532','#F5C928','#111111']
GEN=ROOT/'generated/eye-tracker/body-registration/r017'
OUT=ROOT/'releases/eye-tracker/four-model-project/r020'
groups=[]
for j in range(4):
    parts=[]
    for i in range(4):
        d=np.load(ROOT/f'generated/eye-tracker/body-registration/r020/rat-part-{i}.npz' if j==3 else GEN/f'expected-{j}-{i}.npz')
        m=tm.Trimesh(d['vertices'],d['faces'],process=False)
        parts.append(m)
    groups.append(parts)
merged=[tm.util.concatenate([g[i] for g in groups]) for i in range(4)]
im=Image.new('RGB',(1500,1080),'#f7f7f3');d=ImageDraw.Draw(im)
im.paste(panel(merged,np.eye(3),(980,980),(np.array([0,0,0]),np.array([272,272,100]))),(0,60))
d.rectangle((20,80,960,1020),outline='#8b979e',width=2)
d.text((25,14),'One U1 plate | four assembled models | millimeters, 100% scale',font=font(27),fill='#263644')
for j,title,y in [(2,'Mouse skull + jaw + eyes + plate',70),(3,'Rat skull + jaw + eyes + plate',560)]:
    view=np.array([1.,-.45,.35]);view/=np.linalg.norm(view)
    right=np.cross([0,0,1],view);right/=np.linalg.norm(right);up=np.cross(view,right)
    im.paste(panel(groups[j],[right,up,view],(500,430)),(995,y+40))
    d.text((1000,y),title,font=font(22),fill='#263644')
d.text((25,1040),'White: body / skull     Red: base plate     Yellow: eyes / core     Black: pupils',font=font(24),fill='#263644')
im.save(OUT/'project-preview.png')
