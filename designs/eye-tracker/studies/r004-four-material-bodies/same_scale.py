"""Render both delivered material models in orthographic profile at one shared pixel scale."""
from verify_preview import *

pixels_per_mm=3.5
canvas=Image.new('RGB',(1500,770),'#f7f7f3')
draw=ImageDraw.Draw(canvas)
draw.text((55,20),'Mouse and rat at the same scale',font=font(30),fill='#263644')
for sp,index,ground,label in [('mouse',3,300,'Mouse'),('rat',2,670,'Rat')]:
    record=json.loads((OUT/f'{sp}-validation.json').read_text())
    meshes=read_parts(OUT/record['filename'])
    R=np.array(record['placement_rotation'])
    shift=np.array(record['placement_shift'])
    pose=np.array(REC[index]['fit']['matrix_source_to_checkpoint_mm'])[:3,:3]/REC[index]['fit']['mm_per_source_unit']
    for key,m in list(meshes.items()):
        m.vertices=((m.vertices-shift)@R)@pose
        if len(m.faces)>70000: meshes[key]=m.simplify_quadric_decimation(face_count=70000)
    vertices=np.vstack([m.vertices for m in meshes.values()])
    lo=vertices.min(0)
    draw.line((55,ground,1435,ground),fill='#d8dcdb',width=2)
    triangles=[];depth=[];shades=[]
    for key,color in zip(NAMES,COLORS):
        m=meshes[key];v=m.vertices
        xy=np.column_stack([55+(v[:,1]-lo[1])*pixels_per_mm,ground-(v[:,2]-lo[2])*pixels_per_mm])
        triangles.append(xy[m.faces]);depth.append(v[m.faces,0].mean(1))
        lighting=np.clip(.74+.30*(m.face_normals@np.array([.75,-.35,.55])),.35,1.05)
        shades.append(np.uint8(np.clip(lighting[:,None]*np.array(tuple(bytes.fromhex(color[1:]))),0,255)))
    triangles,depth,shades=map(np.concatenate,[triangles,depth,shades])
    for i in np.argsort(depth):
        draw.polygon(list(map(tuple,triangles[i])),fill=tuple(shades[i]))
    length=86.1 if sp=='mouse' else 231.1
    draw.text((55,ground+10),f'{label} · {length:g} mm nose to tail base',font=font(22),fill='#263644')
x,y=1120,728
draw.line((x,y,x+50*pixels_per_mm,y),fill='#263644',width=4)
for k in range(0,51,10):
    xx=x+k*pixels_per_mm
    draw.line((xx,y-6,xx,y+6),fill='#263644',width=2)
draw.text((x+55,y-32),'50 mm',font=font(22),fill='#263644')
canvas.save(OUT/'mouse-rat-same-scale.png')
