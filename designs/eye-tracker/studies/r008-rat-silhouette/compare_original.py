from pathlib import Path
import sys,json
import numpy as np
import trimesh as tm
from PIL import Image,ImageDraw
HERE=Path('designs/eye-tracker/studies/r008-rat-silhouette').resolve()
sys.path.insert(0,str(HERE));from render import panel,load,GEN,font,pack
rec=pack.REC[2]['fit'];p=Path(rec['source']);assert pack.sha(p)==rec['sha256']
original=tm.load_mesh(p)
# Uniform scale only for comparing silhouettes at the same head/body length.
original.vertices*=rec['mm_per_source_unit']*(225/157.77)
current=load('r007')[0]
canvas=Image.new('RGB',(1400,1240),'#f7f7f3');d=ImageDraw.Draw(canvas)
axes=[[0,1,0],[0,0,1],[1,0,0]]
for row,(mesh,label) in enumerate([(original,'Original Street rat — proportions preserved'),(current,'R007 — stretched torso, reduced bulk, reconstructed face')]):
    # Match each nose and body length at one scale; long original tail is cropped.
    v=mesh.vertices;lo=v.min(0)
    bounds=(np.array([lo[1],lo[2],-100]),np.array([lo[1]+280,lo[2]+120,100]))
    canvas.paste(panel([mesh],axes,(1400,550),bounds),(0,row*610+50))
    d.text((25,row*610+12),label,font=font(27),fill='#263644')
d.text((690,1205),'Same 225 mm head/body length; original tail cropped',font=font(20),fill='#263644')
canvas.save(GEN/'original-comparison.png')
