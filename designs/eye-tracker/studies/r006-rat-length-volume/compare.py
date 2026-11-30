"""Render the curled-tail print in profile and from above at one shared scale."""
from refit import *
from PIL import Image,ImageDraw
from review import font
def main():
    parts=[tm.load_mesh(GEN/f'local-part-{i}.ply') for i in range(4)]
    for i,m in enumerate(parts):
        if len(m.faces)>85000:parts[i]=m.simplify_quadric_decimation(face_count=85000)
    v=np.vstack([m.vertices for m in parts]);lo=v.min(0);hi=v.max(0)
    px=3.7
    canvas=Image.new('RGB',(1200,850),'#f7f7f3');d=ImageDraw.Draw(canvas)
    for row,(axes,ground,title) in enumerate([([1,2,0],355,'Previous · 231 mm · approximately 500 cm3'),([1,2,0],795,'Revised · 225 mm · 367 cm3')]):
        if row==0:
            shown=[tm.load_mesh(GEN.parent/'r005'/f'local-part-{i}.ply') for i in range(4)]
        else:
            shown=parts
        shown=[m.simplify_quadric_decimation(face_count=85000) if len(m.faces)>85000 else m for m in shown]
        d.text((50,row*430+14),title,font=font(27),fill='#263644')
        tris=[];depth=[];shades=[]
        for m,col in zip(shown,pack.COLORS):
            pts=m.vertices[:,axes];xy=np.c_[50+(pts[:,0]-lo[axes[0]])*px,ground-(pts[:,1]-lo[axes[1]])*px]
            tris.append(xy[m.faces]);depth.append(pts[m.faces,2].mean(1))
            light=np.clip(.74+.30*(m.face_normals[:,axes]@[-.35,.55,.75]),.35,1.05)
            shades.append(np.uint8(np.clip(light[:,None]*np.array(tuple(bytes.fromhex(col[1:]))),0,255)))
        tris,depth,shades=map(np.concatenate,[tris,depth,shades])
        for k in np.argsort(depth):d.polygon(list(map(tuple,tris[k])),fill=tuple(shades[k]))
    d.line((930,823,1115,823),fill='#263644',width=4)
    d.text((987,790),'50 mm',font=font(21),fill='#263644')
    canvas.save(OUT/'before-after.png')
if __name__=='__main__':main()


