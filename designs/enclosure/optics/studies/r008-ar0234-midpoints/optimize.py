"""Fixed 2.8 mm AR0234 study; bounded pose search, not a global optimum."""
from pathlib import Path
import copy
import itertools
import json
import numpy as np
from geometry import grid, visibility

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[3] / 'generated/enclosure/r008-ar0234-midpoints'

def layout(height, aim, roll, top_roll):
    cameras = []
    for i, (x, y) in enumerate(((250,45),(455,250),(250,455),(45,250))):
        cameras.append(dict(id=f'C{i+1}', position_mm=[x,y,height],
            target_mm=[250,250,aim], up=[0,0,1], roll_deg=roll))
    cameras.append(dict(id='Top', position_mm=[250,250,450],
        target_mm=[250,250,0], up=[0,1,0], roll_deg=top_roll))
    for c in cameras:
        c.update(sensor_mm=[5.76,3.60], pixels=[1920,1200], focal_mm=2.8,
                 near_mm=70, far_mm=1000, edge_margin=.05)
    return cameras

def metrics(cameras, points):
    count = np.sum([visibility(c,points)[0] for c in cameras],axis=0)
    return {str(n):float(np.mean(count>=n)*100) for n in (2,3,4,5)}

def score(cameras, floor, lower):
    return .6*metrics(cameras,floor)['5']+.4*metrics(cameras,lower)['5']

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    floor,lower=grid(25,floor=True),grid(25,height=200)
    trials=[]
    for h,a,r,t in itertools.product((250,275,300),range(-150,151,25),range(0,180,15),(0,15,30,45)):
        cs=layout(h,a,r,t)
        trials.append((score(cs,floor,lower),h,a,r,t))
    trials.sort(reverse=True)
    floor,lower=grid(12.5,floor=True),grid(12.5,height=200)
    best=max((layout(*t[1:]) for t in trials[:32]), key=lambda c:score(c,floor,lower))
    before=score(best,floor,lower)
    # Allow individual poses to adapt to the rectangular top footprint.
    for step in (10,5):
        for sweep in range(2):
            for i in range(5):
                for field in ('roll_deg','aim','height','yaw') if i<4 else ('roll_deg',):
                    options=[best]
                    for sign in (-1,1):
                        cs=copy.deepcopy(best);c=cs[i]
                        if field=='roll_deg':c['roll_deg']+=sign*step
                        elif field=='aim':c['target_mm'][2]+=sign*step
                        elif field=='height':c['position_mm'][2]=float(np.clip(c['position_mm'][2]+sign*step,250,300))
                        else:
                            d=np.array(c['target_mm'][:2])-c['position_mm'][:2]
                            a=np.deg2rad(sign*step)
                            c['target_mm'][:2]=(np.array(c['position_mm'][:2])+np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])@d).tolist()
                        options.append(cs)
                    best=max(options,key=lambda c:score(c,floor,lower))
    results={region:metrics(best,points) for region,points in (
        ('floor',grid(6.25,floor=True)),('lower',grid(6.25,height=200)),('cube',grid(12.5)))}
    data=dict(cameras=best,coverage=results,candidate_count=len(trials),
        objective='0.6 floor five-view percent + 0.4 lower-200mm five-view percent',
        shortlist_score=before,refined_score=score(best,floor,lower),
        scope='Ideal pinhole frustums with 5 percent edge margin; no occlusion or focus qualification',
        fov_degrees=(2*np.rad2deg(np.arctan(np.array([5.76,3.6])/5.6))).tolist())
    (OUT/'selected-layout.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps(data,indent=2),flush=True)

if __name__=='__main__':main()
