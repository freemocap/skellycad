from pathlib import Path
import sys
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r007-rat-face'))
from render import panel,load,font
GEN=ROOT/'generated/eye-tracker/body-registration/r009'
parts=load('r009')
im=Image.new('RGB',(1400,1100),'#f7f7f3');d=ImageDraw.Draw(im)
side=[[0,1,0],[0,0,1],[1,0,0]]
im.paste(panel(parts,side,(1400,480)),(0,50))
view=np.array([.75,-.35,.56]);view/=np.linalg.norm(view)
right=np.cross([0,0,1],view);right/=np.linalg.norm(right)
up=np.cross(view,right)
im.paste(panel(parts,[right,up,view],(1000,520)),(0,570))
im.paste(panel(parts,[[1,0,0],[0,0,1],[0,-1,0]],(400,460),
              (np.array([-25,22,-300]),np.array([25,76,150]))),(1000,600))
d.text((25,12),'Original Street rat proportions | 190 mm nose to tail root | 449 cm3',font=font(26),fill='#263644')
d.text((25,540),'Full model with curled tail and separate eyes',font=font(25),fill='#263644')
d.text((1020,570),'Face detail',font=font(24),fill='#263644')
im.save(GEN/'rat-review.png')
