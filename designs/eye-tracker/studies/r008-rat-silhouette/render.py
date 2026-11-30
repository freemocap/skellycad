from pathlib import Path
import sys
import numpy as np
import trimesh as tm
from PIL import Image, ImageDraw
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r006-rat-length-volume'))
from refit import pack
from review import font
GEN=ROOT/'generated/eye-tracker/body-registration/r008'
GEN.mkdir(exist_ok=True,parents=True)

def panel(parts, axes, size, bounds=None):
    axes=np.array(axes,dtype=float)
    pts=np.vstack([m.vertices@axes.T for m in parts])
    lo,hi=(pts.min(0),pts.max(0)) if bounds is None else bounds
    scale=min((size[0]-40)/(hi[0]-lo[0]),(size[1]-40)/(hi[1]-lo[1]))
    im=Image.new('RGB',size,'#f7f7f3');d=ImageDraw.Draw(im)
    tri=[];dep=[];col=[]
    for m,c in zip(parts,pack.COLORS):
        p=m.vertices@axes.T
        xy=np.c_[20+(p[:,0]-lo[0])*scale,size[1]-20-(p[:,1]-lo[1])*scale]
        tri.append(xy[m.faces]);dep.append(p[m.faces,2].mean(1))
        normals=m.vertex_normals[m.faces].mean(1)@axes.T
        light=np.clip(.52+.46*(normals@np.array([-.35,.55,.75])),.22,1)
        col.append(np.uint8(light[:,None]*np.array(tuple(bytes.fromhex(c[1:])))))
    tri,dep,col=map(np.concatenate,[tri,dep,col])
    for k in np.argsort(dep):d.polygon(list(map(tuple,tri[k])),fill=tuple(col[k]))
    return im

def load(rev):
    parts=[tm.load_mesh(ROOT/f'generated/eye-tracker/body-registration/{rev}/local-part-{i}.ply') for i in range(4)]
    return parts

if __name__=='__main__':
    rev=sys.argv[1] if len(sys.argv)>1 else 'r006'
    parts=load(rev)
    out=Image.new('RGB',(1500,1000),'#f7f7f3');d=ImageDraw.Draw(out)
    side=[[0,1,0],[0,0,1],[1,0,0]]
    front=[[1,0,0],[0,0,1],[0,-1,0]]
    out.paste(panel(parts,side,(950,540),(np.array([-86,15,-50]),np.array([-31,65,50]))),(0,40))
    out.paste(panel(parts,front,(550,540),(np.array([-25,15,-200]),np.array([25,65,90]))),(950,40))
    out.paste(panel(parts,side,(1500,400)),(0,600))
    d.text((25,10),rev+' actual mesh | face profile, front, complete animal',font=font(26),fill='#263644')
    out.save(GEN/(rev+'-review.png'))
