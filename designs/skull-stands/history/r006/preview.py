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
GEN=ROOT/'generated/skull-stands/r006'
im=Image.new('RGB',(1500,1300),'#f7f7f3');d=ImageDraw.Draw(im)
view=np.array([.45,1,.3]);view/=np.linalg.norm(view)
right=np.cross([0,0,1],view);right/=np.linalg.norm(right);up=np.cross(view,right)
axes=np.array([right,up,view])
def load(sp,name):return tm.load_mesh(GEN/f'{sp}-{name}.stl')
for i,sp in enumerate(['mouse','rat']):
    pack.COLORS=['#648691','#3F5159','#E9CE98']
    base=load(sp,'base');stem=load(sp,'stem');skull=load(sp,'skull-display')
    stem.apply_translation([0,0,10]);skull.apply_translation([0,0,10])
    im.paste(panel([base,stem,skull],axes,(750,720),(np.array([-56,-17,-100]),np.array([56,119,100]))),(i*750,45))
    d.text((i*750+30,15),f'{sp.title()} | detachable keyed stem',font=font(27),fill='#263644')
    pack.COLORS=['#648691','#3F5159','#D99138','#D99138']
    parts=[load(sp,n) for n in ['base-section','stem-section','screw-reference','nut-reference']]
    # Clip the upper stem out of this enlarged lower-joint view.
    import importlib.util
    spec=importlib.util.spec_from_file_location("stand_build",ROOT/"designs/skull-stands/src/build.py")
    build=importlib.util.module_from_spec(spec);spec.loader.exec_module(build)
    clip=build.box([-100,-100,-1],[100,100,32])
    parts[:2]=[build.mesh(build.solid(m)^clip) for m in parts[:2]]
    im.paste(panel(parts,[[1,0,0],[0,0,1],[0,1,0]],(700,400),(np.array([-45,-1,-100]),np.array([45,34,100]))),(i*750+25,790))
    d.text((i*750+30,760),'Center section | hardware in gold',font=font(24),fill='#263644')
    d.text((i*750+30,1190),'12 mm M2.5 screw / rear-loaded captive nut',font=font(22),fill='#263644')
    d.text((i*750+30,1225),'6 x 4 x 1.5 mm key; 0.20 mm side clearance',font=font(21),fill='#263644')
d.text((30,1265),'Actual R006 meshes | top views exploded 10 mm | all dimensions in mm | fit trial pending',font=font(21),fill='#263644')
im.save(GEN/'joint-preview.png')
