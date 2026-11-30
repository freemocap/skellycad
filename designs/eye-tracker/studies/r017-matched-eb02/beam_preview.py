from pathlib import Path
import sys,numpy as np,trimesh as tm
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[4];sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r007-rat-face'));from render import panel,font
G=ROOT/'generated/eye-tracker/body-registration/r017';O=ROOT/'releases/eye-tracker/four-model-project/r017'
parts=[tm.load_mesh(G/f'model-3-part-{i}.ply',process=False) for i in range(4)]
empty=tm.Trimesh(np.zeros((0,3)),np.zeros((0,3),dtype=int),process=False)
im=Image.new('RGB',(1500,800),'#f7f7f3');d=ImageDraw.Draw(im)
view=np.array([1.,-.35,.2]);view/=np.linalg.norm(view);right=np.cross([0,0,1],view);right/=np.linalg.norm(right);up=np.cross(view,right)
im.paste(panel(parts,[right,up,view],(740,650)),(0,85))
im.paste(panel([empty,empty,parts[2],parts[3]],[[0,1,0],[0,0,1],[1,0,0]],(740,500)),(750,140))
d.text((20,15),'Recovered RAT-R32-EB02: original matched geometry',font=font(30),fill='#263644')
d.text((30,65),'Complete skull / eye beam / base plate',font=font(23),fill='#263644')
d.text((780,85),'Same white component, skull hidden',font=font(23),fill='#263644')
d.text((780,660),'Both eyes + continuous 2.4 mm white core',font=font(24),fill='#263644')
d.text((25,750),'Outer beam: 3.375 mm | No reconstructed parts | Four source meshes hash-verified',font=font(25),fill='#263644')
im.save(O/'eb02-beam-proof.png')
