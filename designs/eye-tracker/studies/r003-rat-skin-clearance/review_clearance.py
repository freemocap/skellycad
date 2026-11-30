"""Bound the working-interface clearance, and show the source review models."""
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
import numpy as np
from PIL import Image,ImageDraw
import trimesh as tm

study=Path(__file__).resolve().parent
sys.path.insert(0,str(study.parent/'r002-adult-body-fit'))
from review import colors, projected, font, REC, OUT as parent, INPUTS

out=parent.parent/'r003'
def main():
    rec=json.loads((out/'plate.json').read_text())
    body=tm.load_mesh(out/'body.stl')
    box=np.array(rec['working_bounds_mm'])
    tris=body.triangles
    # Beyond this enlarged rectangle even a purely horizontal separation exceeds 2 mm.
    guard=2.3
    keep=((tris[:,:,:2].max(1)>=box[0,:2]-guard)&(tris[:,:,:2].min(1)<=box[1,:2]+guard)).all(1)
    max_skin=float(tris[keep,:,2].max())
    gap=float(box[0,2]-max_skin)
    assert gap>=2 and guard>=2
    rec.update(highest_nearby_skin_z_mm=max_skin,vertical_clearance_bound_mm=gap,
               euclidean_clearance_bound_mm=min(gap,guard),expanded_footprint_margin_mm=guard,
               triangles_checked=int(keep.sum()))
    (study/'clearance.json').write_text(json.dumps(rec,indent=2))
    canvas=Image.new('RGB',(1280,690),'white');d=ImageDraw.Draw(canvas)
    for row,(sp,idx,label) in enumerate([('mouse',3,'Topo di Strada  /  full mouse'),('rat',2,'Street rat  /  full rat with raised plate')]):
        paths={k:INPUTS/f'{sp}-{k}.stl' for k in colors}
        paths['body']=parent/'mouse-body.stl' if row==0 else out/'body.stl'
        if row: paths['plate']=out/'plate.stl'
        meshes={k:tm.load_mesh(p) for k,p in paths.items()}
        pose=np.array(REC[idx]['fit']['matrix_source_to_checkpoint_mm'])[:3,:3]/REC[idx]['fit']['mm_per_source_unit']
        for k,m in meshes.items():
            if len(m.faces)>65000:meshes[k]=m.simplify_quadric_decimation(face_count=65000)
        n=pose[:,0]-.20*pose[:,1]+.28*pose[:,2]
        for col,keys in enumerate([list(colors),[k for k in colors if k!='body']]):
            keys=([k for k in keys if k!='bone'] if col==0 else keys)
            frame=['body','plate'] if col==0 else ['bone','plate']
            shot=projected(meshes,keys,n,pose[:,2],frame,800 if col==0 else 480,297,.98)
            canvas.paste(shot,(800*col,345*row+42))
        d.text((12,345*row+4),label,font=font(23),fill='#193748')
        d.text((814,345*row+4),'Skull, eyes and base plate',font=font(21),fill='#193748')
    canvas.save(study/'full-models.png')
    fig,ax=plt.subplots(figsize=(7.6,3.9),layout='constrained')
    for file,label,color,style in [(INPUTS/'rat-bone.stl','Skull','#b78941','-'),(out/'body.stl','Skin','#356478','-'),(INPUTS/'rat-plate.stl','Previous plate','#777777','--'),(out/'plate.stl','Raised plate','#8940a0','-')]:
        mesh=tm.load_mesh(file)
        section=mesh.section(plane_normal=[0,1,0],plane_origin=[0,0,0])
        for i,line in enumerate(section.discrete):
            ax.plot(line[:,0],line[:,2],style,color=color,lw=1.6 if label!='Previous plate' else 1,label=label if i==0 else None)
    ax.vlines(5,max_skin,box[0,2],color='#1f2227',lw=2)
    for z in (max_skin,box[0,2]):ax.hlines(z,4.6,5.4,color='#1f2227')
    ax.annotate(f'{gap:.2f} mm\nclearance bound',xy=(5,(max_skin+box[0,2])/2),xytext=(14,6),arrowprops=dict(arrowstyle='-',color='#303030'),fontsize=9)
    ax.set(xlim=(18,-9),ylim=(-5.5,12),aspect='equal',xlabel='Anterior from bregma (mm)',ylabel='Dorsal from bregma (mm)',title='Street rat · midline section')
    ax.legend(ncol=2,fontsize=8,loc='lower right');ax.grid(alpha=.15)
    fig.savefig(study/'rat-section.png',dpi=165)
    print(rec)
if __name__=='__main__': main()
