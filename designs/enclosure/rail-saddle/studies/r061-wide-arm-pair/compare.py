from pathlib import Path
import json
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import numpy as np
from PIL import Image, ImageChops

out=Path(__file__).resolve().parents[4]/'generated/enclosure/r061-wide-arm-pair'
variants=['baseline','standard','compact']
titles=['Original · 51 mm','Wider · 51 mm','Wider · 18 mm']
fig,axes=plt.subplots(1,2,figsize=(10,3.6),layout='constrained')
for ax,name,title in zip(axes,variants[1:],titles[1:]):
    img=Image.open(out/name/'tab-view.png').convert('RGB')
    bounds=ImageChops.difference(img,Image.new('RGB',img.size,'white')).getbbox()
    ax.imshow(img.crop(bounds))
    ax.set_title(title)
    ax.axis('off')
fig.savefig(out/'assemblies.png',dpi=160)
fig,axes=plt.subplots(1,3,figsize=(11,3.4),layout='constrained')
for ax,name,title in zip(axes,variants,titles):
    folder=out/'loads'/f'{name}-gravity-3'
    lines=(folder/'arm.msh').read_text().splitlines()
    nodes=np.loadtxt(lines[lines.index('$Nodes')+2:lines.index('$EndNodes')])
    xyz=np.zeros((int(nodes[:,0].max())+1,3))
    xyz[nodes[:,0].astype(int)]=nodes[:,1:]
    tri=[]
    for row in lines[lines.index('$Elements')+2:lines.index('$EndElements')]:
        vals=list(map(int,row.split()))
        if vals[1]==9:
            a,b,c,d,e,f=vals[-6:]
            tri.extend([(a,d,f),(d,b,e),(f,e,c),(d,e,f)])
    tri=np.array(tri)
    block=(folder/'arm.frd').read_text().split(' -4  TOSTRAIN')[1].split(' -3')[0]
    eyy=np.zeros(len(xyz))
    for row in block.splitlines():
        if row.startswith(' -1'):
            eyy[int(row[3:13])]=float(row[25:37])*1e6
    look=np.array([1,.3,.38])
    look/=np.linalg.norm(look)
    right=np.cross([0,0,1],look)
    right/=np.linalg.norm(right)
    faces=xyz[tri]
    order=np.argsort(faces.mean(axis=1)@look)
    norm=plt.Normalize(-350,350)
    colors=plt.cm.coolwarm(norm(eyy[tri[order]].mean(axis=1)))
    ax.add_collection(PolyCollection(faces[order]@np.stack([right,np.cross(look,right)],axis=1),facecolors=colors,edgecolors=colors,linewidths=.1))
    ax.autoscale()
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title(title)
fig.colorbar(plt.cm.ScalarMappable(norm=norm,cmap='coolwarm'),ax=axes,orientation='horizontal',shrink=.6,extend='both',label='Strain along the arm under 5 N downward (µm/m)')
fig.savefig(out/'strain.png',dpi=160)
