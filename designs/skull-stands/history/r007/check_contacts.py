import sys,json
from pathlib import Path
import numpy as np
from scipy.spatial import ConvexHull
sys.path.insert(0,'designs/skull-stands/src')
from build import GEN,OUT,solid,tm
r=json.loads((OUT/'validation.json').read_text())
for sp in r:
    bone=solid(tm.load_mesh(GEN/f'{sp}-skull-display.stl'));stand=solid(tm.load_mesh(GEN/f'{sp}-assembly-reference.stl'))
    xy=[16,13] if sp=='mouse' else [28,22];samples=[]
    for x in np.arange(-xy[0]/2,xy[0]/2,.25):
      for y in np.arange(-xy[1]/2,xy[1]/2,.25):
        b=bone.ray_cast([x,y,65],[x,y,120]);s=stand.ray_cast([x,y,65],[x,y,120])
        if b and s:
          gap=(b[0].distance-s[-1].distance)*55
          if gap>=-1e-5:samples.append([x,y,gap])
    a=np.array(samples);near=a[a[:,2]<.6]
    hull=ConvexHull(near[:,:2]);margin=-hull.equations[:,-1].max()
    r[sp]['contact_review']=dict(min_gap_mm=float(a[:,2].min()),near_support_sample_count=len(near),support_projection_margin_mm=float(margin),gap_threshold_mm=.6,static_seating_verified=False)
    print(sp,r[sp]['contact_review'])
(OUT/'validation.json').write_text(json.dumps(r,indent=2))
