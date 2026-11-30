"""Render matched CAD and axial strain views from three solved Gmsh meshes."""
import json
from pathlib import Path

import matplotlib as mpl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[4]
out = root / 'generated/enclosure/r028-wide-saddle'
names = ['Solid wide arm', 'First relief pattern', 'Final rear relief']
W, H = 460, 285
def font(size, bold=False):
    return ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf', size)

def load(variant):
    folder = out / (variant + '-3mm')
    lines = (folder/'arm.msh').read_text().splitlines()
    nodes = np.loadtxt(lines[lines.index('$Nodes')+2:lines.index('$EndNodes')])
    xyz = np.zeros((int(nodes[:,0].max())+1,3))
    xyz[nodes[:,0].astype(int)] = nodes[:,1:]
    tri = []
    for line in lines[lines.index('$Elements')+2:lines.index('$EndElements')]:
        v = list(map(int,line.split()))
        if v[1] == 9:
            a,b,c,d,e,f = v[3+v[2]:]
            tri.extend([(a,d,f),(d,b,e),(f,e,c),(d,e,f)])
    tri = np.array(tri)
    field = np.full(len(xyz),np.nan)
    block = (folder/'arm.frd').read_text().split(' -4  TOSTRAIN')[1].split(' -3')[0]
    for line in block.splitlines():
        if line.startswith(' -1'):
            field[int(line[3:13])] = float(line[25:37])*1e6
    strain = field[tri].mean(axis=1)
    assert np.isfinite(strain).all()
    rgb = (mpl.colormaps['coolwarm'](np.clip((strain+400)/800,0,1))[:,:3]*255).astype(int)
    faces = xyz[tri]
    normals = np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
    normals /= np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-15)
    displacement = abs(json.loads((folder/'result.json').read_text())['mean_load_uz_mm'])
    return faces,normals,rgb,displacement

models = [load(v) for v in ['before','trial','after']]
def render(model, angle, elevation):
    faces,normals,rgb,_ = model
    a,e = np.deg2rad([angle,elevation])
    cam = np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
    right = np.array([-np.sin(a),np.cos(a),0])
    up = np.cross(cam,right)
    coords = faces - [0,51,0]
    pixels = np.rint(coords @ np.stack([right,-up],axis=1)*2.32+[W/2,H/2]).astype(int)
    visible = np.flatnonzero(normals@cam > 0)
    order = visible[np.argsort(coords[visible].mean(axis=1)@cam)]
    shade = .53+.47*np.clip(normals@(cam*.6+up*.6-right*.35),0,1)
    colors = (shade[:,None]*[245,174,85]).astype(int)
    images = [Image.new('RGB',(W,H),'#f5f6f8') for _ in range(2)]
    draws = list(map(ImageDraw.Draw,images))
    for i in order:
        poly = pixels[i].reshape(-1).tolist()
        for draw, color in zip(draws,(colors[i],rgb[i])):
            draw.polygon(poly,fill=tuple(color))
    return images

def sheet(angle,elevation):
    img=Image.new('RGB',(W*3,720),'white')
    d=ImageDraw.Draw(img)
    for i,model in enumerate(models):
        x=i*W
        d.text((x+16,10),names[i],font=font(24,True),fill='#172537')
        d.text((x+16,44),f'{model[3]:.3f} mm downward at shoe',font=font(17),fill='#243956')
        for j,view in enumerate(render(model,angle,elevation)):
            img.paste(view,(x,77+j*(H+4)))
    d.text((18,665),'Axial strain along arm (µε)',font=font(19,True),fill='#172537')
    bar=np.tile((mpl.colormaps['coolwarm'](np.linspace(0,1,400))[:,:3]*255).astype('uint8'),(14,1,1))
    img.paste(Image.fromarray(bar),(370,665))
    for x,t in [(350,'−400'),(563,'0'),(749,'+400')]:
        d.text((x,683),t,font=font(15),fill='#172537')
    d.text((815,661),'Blue  compression     Red  tension',font=font(19),fill='#172537')
    d.text((815,687),'5 N downward  ·  undeformed geometry',font=font(16),fill='#34465b')
    return img

sheet(-24,42).save(out/'strain-comparison.png')
frames=[sheet(a,32+22*np.cos(np.deg2rad(a))).resize((990,516)) for a in range(-24,336,15)]
frames[0].save(out/'strain-turntable.gif',save_all=True,append_images=frames[1:],duration=210,loop=0)

