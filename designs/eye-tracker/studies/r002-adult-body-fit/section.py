"""Plot the sagittal intersection curves from the final meshes in the bregma frame."""
from fit import *
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection

fig,axes=plt.subplots(1,2,figsize=(9,3.4),layout='constrained')
for ax,sp in zip(axes,['mouse','rat']):
    basis=np.eye(3);origin=np.zeros(3)
    if sp=='mouse':
        eyes=json.loads((ROOT/'designs/eye-tracker/mouse/anatomy/history/r004-landmark-eyes/placement.json').read_text())
        basis=np.array(eyes['skull_basis_columns']);origin=np.array(eyes['skull_origin_world_mm'])
    for k,color in [('bone','#b68638'),('body','#385f70'),('plate','#9448a5')]:
        mesh=tm.load_mesh((OUT if k=='body' else INPUTS)/f'{sp}-{k}.stl')
        segments=tm.intersections.mesh_plane(mesh,basis[:,1],origin)
        data=((segments-origin)@basis)[:,:,[0,2]]
        ax.add_collection(LineCollection(data,colors=color,linewidths=1.3 if k=='bone' else 2,label=k.capitalize()))
        if k=='bone':
            pts=(mesh.vertices-origin)@basis
            mn,mx=pts.min(0),pts.max(0)
    ax.scatter(0,0,marker='+',color='black',s=36,label='Bregma')
    ax.set_xlim(mx[0]+(5 if sp=='mouse' else 10),mn[0]-4)
    ax.set_ylim(mn[2]-4,mx[2]+11)
    ax.set_aspect('equal');ax.set_title(sp.capitalize());ax.set_xlabel('Anterior from bregma (mm)')
    ax.set_ylabel('Dorsal from bregma (mm)');ax.grid(alpha=.15)
axes[1].legend(loc='lower right',fontsize=7)
fig.savefig(STUDY/'midline.png',dpi=170)
