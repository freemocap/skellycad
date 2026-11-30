"""Matched stem-only finite-element fields; same load and color scale."""
from pathlib import Path
import json,numpy as np
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
ROOT=Path(__file__).resolve().parents[3];GEN=ROOT/'generated/skull-stands/r003'
models=[];results={}
for sp in ['mouse','rat']:
    for rev in ['before','after']:
        folder=GEN/f'{sp}-{rev}-1mm';lines=(folder/'arm.msh').read_text().splitlines()
        nodes=np.loadtxt(lines[lines.index('$Nodes')+2:lines.index('$EndNodes')]);xyz=np.zeros((int(nodes[:,0].max())+1,3));xyz[nodes[:,0].astype(int)]=nodes[:,1:]
        tris=[]
        for line in lines[lines.index('$Elements')+2:lines.index('$EndElements')]:
            v=list(map(int,line.split()))
            if v[1]==9:
                a,b,c,d,e,f=v[3+v[2]:];tris.extend([(a,d,f),(d,b,e),(f,e,c),(d,e,f)])
        tris=np.array(tris);field=np.full(len(xyz),np.nan)
        block=(folder/'arm.frd').read_text().split(' -4  TOSTRAIN')[1].split(' -3')[0]
        for line in block.splitlines():
            if line.startswith(' -1'):field[int(line[3:13])]=float(line[37:49])*1e6
        pts=xyz[tris];norm=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);front=norm[:,1]<-1e-9
        strain=field[tris].mean(1)
        assert np.isfinite(strain).all()
        fine=json.loads((folder/'result.json').read_text());coarse=json.loads((GEN/f'{sp}-{rev}-2mm/result.json').read_text())
        # Work-conjugate load-point displacement includes cap rotation and applied moment.
        effective=2*fine['strain_energy_Nmm']
        results[f'{sp}-{rev}']=dict(effective_load_point_deflection_mm=effective,mean_cap_uz_mm=fine['mean_load_uz_mm'],strain_energy_Nmm=fine['strain_energy_Nmm'],coarse_effective_deflection_mm=2*coarse['strain_energy_Nmm'],force_N=1,mesh_mm=1,base_fixture_nodes=fine['fixture_nodes'],loaded_nodes=fine['load_nodes'])
        models.append((sp,rev,pts[front][:,:,[0,2]],strain[front],effective))
limit=float(np.ceil(max(np.percentile(abs(m[3]),99.5) for m in models)/100)*100)
fig,axes=plt.subplots(1,4,figsize=(11,6),layout='constrained')
for ax,(sp,rev,tri,strain,disp) in zip(axes,models):
    collection=PolyCollection(tri,array=strain,cmap='coolwarm',clim=(-limit,limit),edgecolors='none');ax.add_collection(collection)
    ax.set(xlim=(-26,15),ylim=(5,77),aspect='equal',xlabel='X (mm)',title=f'{sp.title()} {"R002" if rev=="before" else "R003"}\n{disp:.4f} mm at load point')
    ax.annotate('',xy=(0,70),xytext=(0,77),arrowprops=dict(arrowstyle='->',color='#202020'))
    ax.plot([-10,0],[8 if sp=='mouse' else 9]*2,color='#333',lw=3)
axes[0].set_ylabel('Height (mm)')
fig.colorbar(collection,ax=axes,label='Vertical normal strain Ezz (microstrain); shared clipped scale',shrink=.75)
fig.suptitle('Same 1 N vertical load at skull centerline | stem-only comparison',fontsize=14)
fig.supxlabel('Clamped base junction; rigid cradle load transfer. E = 2000 MPa, Poisson = 0.35 assumed. Layer adhesion not modeled.',fontsize=9)
fig.savefig(GEN/'strain-comparison.png',dpi=160)
for sp in ['mouse','rat']:
    results[sp+'_improvement_percent']=100*(1-results[f'{sp}-after']['effective_load_point_deflection_mm']/results[f'{sp}-before']['effective_load_point_deflection_mm'])
(GEN/'load-comparison.json').write_text(json.dumps(results,indent=2));print(json.dumps(results,indent=2))
