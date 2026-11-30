from pathlib import Path
import sys,numpy as np,trimesh as tm
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r007-rat-face'))
from render import panel,font
OUT=ROOT/'releases/eye-tracker/four-model-project/r012'
im=Image.new('RGB',(1200,1160),'#f7f7f3');d=ImageDraw.Draw(im)
for row,(rev,label) in enumerate([('r011','Before'),('r012','After: smoother muzzle and cheeks, slightly larger pupils')]):
    parts=[tm.load_mesh(ROOT/f'generated/eye-tracker/body-registration/{rev}'/(f'candidate-0-{i}.ply' if rev=='r012' else f'model-0-part-{i}.ply')) for i in range(4)]
    for i,m in enumerate(parts):
        if len(m.faces)>150000:parts[i]=m.simplify_quadric_decimation(face_count=150000)
    im.paste(panel(parts,[[0,1,0],[0,0,1],[1,0,0]],(700,520),(np.array([138,15,0]),np.array([169,39,300]))),(0,row*580+50))
    im.paste(panel(parts,[[1,0,0],[0,0,1],[0,-1,0]],(500,520),(np.array([220,15,0]),np.array([246,39,300]))),(700,row*580+50))
    d.text((20,row*580+10),label,font=font(25),fill='#263644')
im.save(OUT/'mouse-face-comparison.png')
