"""Render measured body silhouettes and plate exposure in the skull frame."""
from fit import *
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm

colors={'body':(176,184,186),'bone':(229,187,120),'plate':(156,85,192),'sclera1':(77,190,200),'sclera2':(77,190,200),'cornea1':(32,110,175),'cornea2':(32,110,175)}
def font(size):
    return ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',size)
def projected(meshes,keys,camera,up,framekeys,w,h,scale_mult=1):
    n=camera/np.linalg.norm(camera)
    u=np.cross(up,n);u/=np.linalg.norm(u)
    m=np.stack([u,np.cross(n,u),n])
    pts=np.vstack([meshes[k].vertices@m.T for k in framekeys])
    lo=pts.min(0);hi=pts.max(0)
    center=(lo+hi)/2
    scale=min((w-38)/(hi[0]-lo[0]),(h-28)/(hi[1]-lo[1]))*scale_mult
    tris=[];depth=[];shade=[]
    for k in keys:
        mesh=meshes[k];p=mesh.vertices@m.T-center;xy=p[:,:2]*[scale,-scale]+[w/2,h/2]
        f=mesh.faces
        tris.append(xy[f]);depth.append(p[f,2].mean(1))
        light=np.clip(.7+.35*(mesh.face_normals@m.T@[-.35,.53,.75]),.34,1.05)
        shade.append(np.uint8(np.clip(light[:,None]*colors[k],0,255)))
    im=Image.new('RGB',(w,h),'#f5f5f2');d=ImageDraw.Draw(im)
    tris,depth,shade=map(np.concatenate,[tris,depth,shade])
    for k in np.argsort(depth):d.polygon(list(map(tuple,tris[k])),fill=tuple(shade[k]))
    return im
def heights(mesh,rays,dirs,basis):
    hits,idx,_=mesh.ray.intersects_location(rays,dirs)
    h=np.full(len(rays),-np.inf)
    np.maximum.at(h,idx,hits@basis[:,2])
    return h

def main():
    canvas=Image.new('RGB',(1440,745),'white');draw=ImageDraw.Draw(canvas)
    for x,title in [(16,'Whole animal'),(494,'Eye and plate in profile'),(974,'Plate from above')]:
        draw.text((x,3),title,font=font(24),fill='#193748')
    fig,axs=plt.subplots(1,2,figsize=(8.5,3.9),layout='constrained')
    for row,(sp,i,label) in enumerate([('mouse',3,'Topo di Strada'),('rat',2,'Street rat')]):
        r=json.loads((OUT/f'{sp}.json').read_text())
        meshes={k:tm.load_mesh((OUT if k=='body' else INPUTS)/f'{sp}-{k}.stl') for k in colors}
        basis=np.eye(3);origin=np.zeros(3)
        if sp=='mouse':
            geom=json.loads((ROOT/'designs/eye-tracker/mouse/anatomy/history/r004-landmark-eyes/placement.json').read_text())
            basis=np.array(geom['skull_basis_columns']);origin=np.array(geom['skull_origin_world_mm'])
        plate=(meshes['plate'].vertices-origin)@basis
        lo,hi=plate.min(0),plate.max(0)
        step=.2
        xs=np.arange(lo[0],hi[0]+step,step);ys=np.arange(lo[1],hi[1]+step,step)
        x,y=np.meshgrid(xs,ys); world=np.c_[x.ravel(),y.ravel(),np.full(x.size,hi[2]+60)]@basis.T+origin
        dirs=np.tile(-basis[:,2],(len(world),1))
        top=heights(meshes['plate'],world,dirs,basis);skin=heights(meshes['body'],world,dirs,basis)
        valid=np.isfinite(top)&np.isfinite(skin);diff=np.full(len(top),np.nan);diff[valid]=top[valid]-skin[valid]
        r['plate']=dict(AP_extent_from_bregma_mm=[lo[0],hi[0]],ML_extent_from_midline_mm=[lo[1],hi[1]],sample_pitch_mm=step,paired_points=int(valid.sum()),sampled_upper_plate_minus_skin_mm=np.percentile(diff[valid],[0,50,100]).tolist(),fraction_above=float((diff[valid]>0).mean()))
        (STUDY/f'{sp}-validation.json').write_text(json.dumps(r,indent=2))
        ax=axs[row];im=ax.pcolormesh(xs,ys,diff.reshape(x.shape),shading='nearest',cmap='PuOr_r',norm=TwoSlopeNorm(0,-10,10))
        ax.plot(0,0,'k+',ms=9);ax.axhline(0,color='k',alpha=.2,lw=.7);ax.set_aspect('equal');ax.set_xlabel('Anterior from bregma (mm)');ax.set_ylabel('Left of midline (mm)');ax.set_title(label)
        for k,mesh in meshes.items():
            if len(mesh.faces)>48000:meshes[k]=mesh.simplify_quadric_decimation(face_count=48000)
        pose=np.array(REC[i]['fit']['matrix_source_to_checkpoint_mm'])[:3,:3]/REC[i]['fit']['mm_per_source_unit']
        up=pose[:,2];side=pose[:,0]
        use=['body','plate','sclera1','cornea1','sclera2','cornea2']
        y0=44+row*350
        draw.text((16,y0),f'{label}   ·   {r["fitted_side_chord_mm"]:.1f} mm nose to tail base',font=font(21),fill='#193748')
        for col,(normal,top,frame) in enumerate([(side-.13*pose[:,1]+.12*up,up,['body','plate']),(basis@np.array([.20,1.,.09]),basis[:,2],['bone','plate']),(basis[:,2],basis[:,0],['bone','plate'])]):
            snap=projected(meshes,use,normal,top,frame,480,306,.82 if col else 1)
            canvas.paste(snap,(480*col,y0+32))
    fig.colorbar(im,ax=axs,label='Upper plate minus skin (mm)',shrink=.8)
    fig.savefig(STUDY/'plate-height.png',dpi=165)
    canvas.save(STUDY/'fitted-bodies.png')
if __name__=='__main__':
    main()

