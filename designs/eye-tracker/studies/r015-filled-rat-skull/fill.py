from pathlib import Path
import sys,json,numpy as np,trimesh as tm,manifold3d as md
from scipy import ndimage as ndi
from skimage.measure import marching_cubes
from skimage.morphology import convex_hull_image
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'))
import package as p
G=ROOT/'generated/eye-tracker/body-registration/r015'
def load(path):
 d=np.load(path);return tm.Trimesh(d['vertices'],d['faces'],process=False)
original=load(G.parent/'r014/rat-part-0.npz');bone=p.solid(original)
pitch=.15
# Use the preserved cranium alone to avoid filling the open mouth or jaw gap.
reference=p.solid(load(G.parent/'r014/manifold.npz'))
cranium=p.mesh(max(reference.decompose(),key=lambda c:c.volume()))
vox=cranium.voxelized(pitch);a=np.pad(vox.matrix,8);origin=vox.transform[:3,3]-8*pitch
xs=origin[0]+np.arange(a.shape[0])*pitch;ys=origin[1]+np.arange(a.shape[1])*pitch;zs=origin[2]+np.arange(a.shape[2])*pitch
core=np.zeros_like(a)
for i,x in enumerate(xs):
 # Fill the medial cranial/nasal envelope; exclude lateral orbits and arches.
 allowed=(np.abs(ys)<(9.0 if x<3 else 6.3 if x<9 else 4.3))[:,None] & (zs>(-12.5 if x<3 else -9.0))[None,:]
 section=a[i]&allowed
 if section.any():
  filled=convex_hull_image(section)
  core[i]=filled & allowed
# Only the added interior is voxel-derived. Original exterior mesh is retained.
core=ndi.binary_erosion(core,iterations=1)
v,f,_,_=marching_cubes(core.astype(np.float32),.5,spacing=(pitch,)*3)
m=tm.Trimesh(v+origin,f);m.invert()
fill=p.solid(m);combined=bone+fill
others=[p.solid(load(G.parent/f'r014/rat-part-{i}.npz')) for i in range(1,4)]
result=combined
for s in others:result=result-s
parts=[result]+others
for i,s in enumerate(parts):
 m=p.mesh(s);assert m.is_watertight
 np.savez_compressed(G/f'rat-part-{i}.npz',vertices=m.vertices,faces=m.faces)
np.savez_compressed(G/'interior-core.npz',vertices=p.mesh(fill).vertices,faces=p.mesh(fill).faces)
report=dict(method='Boolean-add filled medial cranial and nasal interior to preserved R014 exterior',pitch_mm=pitch,original_volume_mm3=bone.volume(),filled_volume_mm3=result.volume(),added_volume_mm3=(result-bone).volume(),removed_volume_mm3=(bone-result).volume(),watertight=True,exterior_remeshed=False)
(G/'solid-report.json').write_text(json.dumps(report,indent=2));print(report)
# Generate actual solid cross-sections with sections.py.
