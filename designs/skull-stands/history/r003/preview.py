from pathlib import Path
import sys,numpy as np,trimesh as tm
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'designs/eye-tracker/studies/r007-rat-face'))
from render import panel,font,pack
def panel(parts,axes,size,bounds=None):
    axes=np.array(axes);allpts=np.vstack([m.vertices@axes.T for m in parts])
    lo,hi=(allpts.min(0),allpts.max(0)) if bounds is None else bounds
    scale=min((size[0]-40)/(hi[0]-lo[0]),(size[1]-40)/(hi[1]-lo[1]))
    pixels=np.full((size[1],size[0],3),[247,247,243],dtype=np.uint8)
    depth=np.full((size[1],size[0]),-np.inf)
    for m,color in zip(parts,pack.COLORS):
        p=m.vertices@axes.T;xy=np.c_[20+(p[:,0]-lo[0])*scale,size[1]-20-(p[:,1]-lo[1])*scale]
        normals=m.vertex_normals@axes.T
        base=np.array(tuple(bytes.fromhex(color[1:])))
        for f in m.faces:
            tri=xy[f];xmin,ymin=np.maximum(np.floor(tri.min(0)).astype(int),0);xmax,ymax=np.minimum(np.ceil(tri.max(0)).astype(int),np.array(size)-1)
            if xmin>xmax or ymin>ymax:continue
            a,b,c=tri;den=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
            if abs(den)<1e-10:continue
            xx,yy=np.meshgrid(np.arange(xmin,xmax+1)+.5,np.arange(ymin,ymax+1)+.5)
            u=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/den
            v=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/den;w=1-u-v
            z=u*p[f[0],2]+v*p[f[1],2]+w*p[f[2],2]
            target=depth[ymin:ymax+1,xmin:xmax+1];mask=(u>=0)&(v>=0)&(w>=0)&(z>target)
            light=.57+.43*(normals[f].mean(0)@np.array([-.35,.55,.75]));shade=np.uint8(np.clip(light,.2,1)*base)
            target[mask]=z[mask];pixels[ymin:ymax+1,xmin:xmax+1][mask]=shade
    return Image.fromarray(pixels)
pack.COLORS=['#3F5159','#E9CE98']
GEN=ROOT/'generated/skull-stands/r003';OUT=ROOT/'releases/skull-stands/r003'
im=Image.new('RGB',(1500,1120),'#f7f7f3');d=ImageDraw.Draw(im)
view=np.array([.45,1,.3]);view/=np.linalg.norm(view)
right=np.cross([0,0,1],view);right/=np.linalg.norm(right);up=np.cross(view,right)
axes=np.array([right,up,view])
for i,sp in enumerate(['mouse','rat']):
    stand=tm.load_mesh(OUT/f'{sp}-skull-stand.stl');skull=tm.load_mesh(GEN/f'{sp}-skull-display.stl')
    im.paste(panel([stand,skull],axes,(750,720),(np.array([-56,-17,-100]),np.array([56,108,100]))),(i*750,60))
    d.text((i*750+30,15),f'{sp.title()} skull stand | 75 mm clearance',font=font(28),fill='#263644')
    base=tm.load_mesh(GEN/f'{sp}-base.stl')
    bottom=np.array([[1,0,0],[0,.94,-.342],[0,-.342,-.94]])
    im.paste(panel([base],bottom,(430,290)),(i*750+30,820))
    d.text((i*750+30,785),'Underside nickel pockets',font=font(24),fill='#263644')
    d.text((i*750+465,875),'4 nickels / 20 g' if sp=='mouse' else '8 nickels / 40 g',font=font(23),fill='#263644')
    d.text((i*750+465,915),'2 coins per pocket',font=font(21),fill='#263644')
    d.text((i*750+465,950),'Recessed glue-in caps',font=font(20),fill='#263644')
im.save(GEN/'stands-preview.png')
