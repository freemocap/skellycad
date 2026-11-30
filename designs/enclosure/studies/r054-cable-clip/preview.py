from pathlib import Path
import trimesh
from matplotlib import pyplot as plt
from matplotlib.patches import Circle
out=Path(__file__).resolve().parents[4]/'generated/enclosure/r054-cable-clip'
fig,axes=plt.subplots(1,2,figsize=(6,4.5),sharex=True,sharey=True)
for ax,name,title in zip(axes,['original','cable-clip'],['Original hook','Cable keeper']):
    mesh=trimesh.load_mesh(out/(name+'.stl'))
    if name=='cable-clip':
        assert mesh.is_volume and len(mesh.split())==1
        mesh.apply_transform(trimesh.transformations.rotation_matrix(-1.5707963267948966,[1,0,0]))
    for line in mesh.section([0,1,0],[0,6,0]).discrete:
        ax.fill(line[:,0],line[:,2],color='#427681')
    ax.add_patch(Circle((0,-20),3,color='#e6a34d'))
    ax.set_aspect('equal');ax.axis('off');ax.set_title(title)
axes[1].annotate('4.84 mm throat',(-5.2,-18),(-11,-32),arrowprops=dict(arrowstyle='->'))
fig.suptitle('Side section with a 6 mm cable');fig.tight_layout()
fig.savefig(out/'comparison.png',dpi=165)
