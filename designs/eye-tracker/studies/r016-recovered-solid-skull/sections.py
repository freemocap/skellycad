from pathlib import Path
import sys,json,numpy as np,trimesh as tm,manifold3d as md
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
from skimage.morphology import convex_hull_image
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'))
import package as p
G=ROOT/'generated/eye-tracker/body-registration/r016'
def load(path):
 d=np.load(path);return tm.Trimesh(d['vertices'],d['faces'],process=False)
bone=p.solid(load(G.parent/'r014/rat-part-0.npz'))
result=p.solid(load(G/'rat-part-0.npz'))
others=[p.solid(load(G/f'rat-part-{i}.npz')) for i in range(1,4)]
# Actual solid cross-sections; each closed path is a boundary of occupied material.
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.path import Path as MPath
from matplotlib.patches import PathPatch
fig,axs=plt.subplots(2,5,figsize=(15,7),sharex=True,sharey=True)
for row,s in enumerate([bone,result]):
 rotated=s.rotate([0,90,0])
 for col,x in enumerate([-10,-5,0,5,14]):
  ax=axs[row,col];polys=rotated.slice(-x).to_polygons();paths=[]
  for poly in polys:
   poly=np.asarray(poly);coords=np.vstack([poly,poly[0]]);codes=[MPath.MOVETO]+[MPath.LINETO]*(len(poly)-1)+[MPath.CLOSEPOLY];paths.append(MPath(coords,codes))
  if paths:ax.add_patch(PathPatch(MPath.make_compound_path(*paths),facecolor='#858b92',edgecolor='#343a40',lw=.35))
  ax.set_xlim(-17,4);ax.set_ylim(-14,14);ax.set_aspect('equal');ax.grid(alpha=.15);ax.set_title(f'X = {x} mm');ax.set_xlabel('Z (mm)')
  if col==0:ax.set_ylabel(('R014: hollow' if row==0 else 'Recovered R02')+'\nY (mm)')
for row in range(2):
 for col,x in enumerate([-10,-5,0,5,14]):
  for part,color in zip(others,['#D53532','#FFFFFF','#111111']):
   paths=[]
   for poly in part.rotate([0,90,0]).slice(-x).to_polygons():
    poly=np.asarray(poly);paths.append(MPath(np.vstack([poly,poly[0]]),[MPath.MOVETO]+[MPath.LINETO]*(len(poly)-1)+[MPath.CLOSEPOLY]))
   if paths:axs[row,col].add_patch(PathPatch(MPath.make_compound_path(*paths),facecolor=color,edgecolor='#343a40',lw=.35))
fig.suptitle('Actual rat assembly sections: gray = skull material, red = base plate',fontsize=15)
fig.tight_layout();fig.savefig(ROOT/'releases/eye-tracker/four-model-project/r016/filled-sections.png',dpi=150)
