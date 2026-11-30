"""Render matched CAD and axial strain views from three solved Gmsh meshes."""
import json
from pathlib import Path

import matplotlib as mpl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parents[4]
out = root / 'generated/enclosure/r060-double-t-wrap'
names = ['Previous wrap','Double T wrap','Double T wrap']
W, H = 460, 285
def font(size, bold=False):
    return ImageFont.truetype('segoeuib.ttf' if bold else 'segoeui.ttf', size)

def load(variant):
    folder = (out.parent/'r059-wraparound-top-t'/'after-2mm') if variant == 'before' else out / (variant + '-2mm')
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
    rgb = (mpl.colormaps['coolwarm'](np.clip((strain+2000)/4000,0,1))[:,:3]*255).astype(int)
    faces = xyz[tri]
    normals = np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
    normals /= np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-15)
    displacement = abs(json.loads((folder/'result.json').read_text())['mean_load_uz_mm'])
    return faces,normals,rgb,displacement

models = [load(v) for v in ['before','after','lip']]
def render(model, angle, elevation):
    faces,normals,rgb,_ = model
    a,e = np.deg2rad([angle,elevation])
    cam = np.array([np.cos(a)*np.cos(e),np.sin(a)*np.cos(e),np.sin(e)])
    right = np.array([-np.sin(a),np.cos(a),0])
    up = np.cross(cam,right)
    coords = faces - [0,13,-3]
    pixels = np.rint(coords @ np.stack([right,-up],axis=1)*4.1+[W/2,H/2]).astype(int)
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

img = Image.new("RGB",(W*3,710),"white")
d = ImageDraw.Draw(img)
for i,model in enumerate(models):
    x = i*W
    d.text((x+15,8),names[i],font=font(23,True),fill="#19354a")
    fixture = "Perimeter screw seats fixed" if i < 2 else "Lower lip bearing lands fixed"
    d.text((x+15,40),fixture,font=font(17),fill="#19354a")
    d.text((x+15,63),f"Mean upward displacement   {model[3]:.3f} mm",font=font(16),fill="#19354a")
    for j,rendered in enumerate(render(model,55,29)):
        img.paste(rendered,(x,89+j*H))
d.text((16,660),"25 N upward per joint   |   2 mm mesh   |   longitudinal strain Eyy (microstrain)",font=font(18),fill="#19354a")
bar = np.tile((mpl.colormaps["coolwarm"](np.linspace(0,1,240))[:,:3]*255).astype("uint8"),(14,1,1))
img.paste(Image.fromarray(bar),(825,666))
for x,label in ((760,"-2000"),(940,"0"),(1075,"+2000")):
    d.text((x,682 if x==940 else 662),label,font=font(16),fill="#19354a")
img.save(out/"lift-comparison.png")


