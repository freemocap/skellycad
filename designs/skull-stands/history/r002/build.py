"""Matching lift-off display stands, millimeters; original skull meshes preserved."""
from pathlib import Path
import sys,json,hashlib
import numpy as np
import trimesh as tm
import manifold3d as md
from scipy.ndimage import minimum_filter
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'designs/eye-tracker/studies/r004-four-material-bodies'))
from package import solid,mesh
GEN=ROOT/'generated/skull-stands/r002';OUT=ROOT/'releases/skull-stands/r002'
GEN.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sphere(c,r):
    m=tm.creation.icosphere(subdivisions=2,radius=r);m.apply_translation(c);return solid(m)
def hull_sections(points):return solid(tm.convex.convex_hull(np.vstack(points)))
def ring(x,y,z,rx,ry):
    a=np.linspace(0,2*np.pi,96,endpoint=False)
    return np.c_[x+rx*np.cos(a),y+ry*np.sin(a),np.full(len(a),z)]

def main():
    reports={}
    for sp,base_xy,thick,cradle_xy,rod in [('mouse',(66,52),8,(16,13),3.2),('rat',(88,68),9,(28,22),4.)]:
        source=ROOT/f'designs/skull-stands/references/{sp}-skull-{"r23" if sp=="mouse" else "r02"}.stl'
        skull=tm.load_mesh(source)
        assert skull.is_watertight
        shift=np.r_[-skull.center_mass[:2],75-skull.bounds[0,2]]
        skull.apply_translation(shift);skull.export(GEN/f'{sp}-skull-display.stl')
        bone=solid(skull)
        rx,ry=np.array(base_xy)/2
        base=hull_sections([ring(0,0,0,rx-1,ry-1),ring(0,0,1,rx,ry),ring(0,0,thick-1.5,rx,ry),ring(0,0,thick,rx-1.5,ry-1.5)])
        # Smooth swept rear stem; overlapping convex segments form a continuous solid.
        t=np.linspace(0,1,25)
        centers=np.c_[-5-11*np.sin(np.pi*t),np.zeros(len(t)),thick-1+(74-thick+1)*t]
        centers[:,0]+=.8*np.clip((t-.8)/.2,0,1)**2
        flare=1+.65*np.clip(1-t/.27,0,1)**2+.35*np.clip((t-.80)/.20,0,1)**2
        radii=rod*(1-.18*t)*flare
        rings=[ring(*c,r,r) for c,r in zip(centers,radii)]
        (GEN/f'{sp}-stem-sections.json').write_text(json.dumps(dict(centers=centers.tolist(),radii=radii.tolist(),base_height=thick),indent=2))
        stem=md.Manifold.batch_boolean([hull_sections([a,b]) for a,b in zip(rings[:-1],rings[1:])],md.OpType.Add)
        # Fitted cradle: lower-envelope sampling yields an upward-removable saddle.
        nx,ny=41,33
        xs=np.linspace(-cradle_xy[0]/2,cradle_xy[0]/2,nx)
        ys=np.linspace(-cradle_xy[1]/2,cradle_xy[1]/2,ny)
        x,y=np.meshgrid(xs,ys,indexing='ij');pts=np.c_[x.ravel(),y.ravel()]
        upper=[];contacts=[]
        cap=76.5 if sp=='mouse' else 77
        rear_x,rear_radius=(-5,2.5) if sp=='mouse' else (-9,3.5)
        for px,py in pts:
            hits=bone.ray_cast([px,py,65],[px,py,120])
            z=65+hits[0].distance*55 if hits else 73
            # Manifold RayHit distance is normalized along the segment.
            rear=((px-rear_x)**2+py**2)<rear_radius**2
            upper.append(max(73,min(z-.18,105 if rear else cap)))
        upper=minimum_filter(np.array(upper).reshape(nx,ny),size=3,mode='nearest').ravel()
        top=np.c_[pts,upper];bottom=np.c_[pts,np.full(len(pts),72.)]
        vertices=np.vstack([top,bottom]);n=len(pts);faces=[]
        for i in range(nx-1):
            for j in range(ny-1):
                a=i*ny+j;b=a+ny;c=b+1;d=a+1
                faces.extend([[a,b,c],[a,c,d],[a+n,c+n,b+n],[a+n,d+n,c+n]])
        boundary=list(range(0,n,ny))+list(range(n-ny+1,n))+list(range(n-ny-1,ny-2,-ny))+list(range(ny-2,0,-1))
        for a,b in zip(boundary,boundary[1:]+boundary[:1]):faces.extend([[a,a+n,b+n],[a,b+n,b]])
        saddle_mesh=tm.Trimesh(vertices,np.array(faces),process=True)
        if saddle_mesh.volume<0:saddle_mesh.invert()
        assert saddle_mesh.is_watertight
        cradle=solid(saddle_mesh)
        rounded=hull_sections([ring(0,0,71,cradle_xy[0]/2,cradle_xy[1]/2),ring(0,0,110,cradle_xy[0]/2,cradle_xy[1]/2)])
        cradle=cradle^rounded
        # Trim interpolation overshoots with the skull shifted slightly downward.
        for dz in [-.18,0,.25,.5,1,2,4,8,15]:
            cradle=cradle-bone.translate([0,0,dz])
        cradle=max(cradle.decompose(),key=lambda s:s.volume())
        stand=base+stem+cradle
        assert len(stand.decompose())==1
        collisions=[]
        for dz in [0,.25,.5,1,2,4,8,15]:
            overlap=(stand^bone.translate([0,0,dz])).volume();collisions.append(overlap)
        assert max(collisions)<1e-5,collisions
        final=mesh(stand)
        assert final.is_watertight and final.is_winding_consistent
        final.export(OUT/f'{sp}-skull-stand.stl')
        mesh(base).export(GEN/f'{sp}-base.stl');mesh(stem).export(GEN/f'{sp}-stem.stl');mesh(cradle).export(GEN/f'{sp}-cradle.stl')
        # Conservative simple mass-distribution scenarios; actual infill is unspecified.
        cases=[]
        for fraction in [1,.25]:
            mass_stand=final.volume*fraction;mass_skull=skull.volume
            com=(final.center_mass*mass_stand+skull.center_mass*mass_skull)/(mass_stand+mass_skull)
            margin=min(rx-1,ry-1)-np.linalg.norm(com[:2])
            cases.append(dict(stand_relative_density=fraction,skull_relative_density=1,center_of_mass_mm=com.tolist(),conservative_edge_margin_mm=margin,static_tip_angle_deg=float(np.degrees(np.arctan(margin/com[2])))))
        reports[sp]=dict(source=str(source.relative_to(ROOT)),source_sha256=sha(source),skull_translation_mm=shift.tolist(),skull_size_mm=skull.extents.tolist(),base_size_mm=[*base_xy,thick],skull_lowest_height_mm=75,stand_size_mm=final.extents.tolist(),stand_volume_cm3=final.volume/1000,cradle_size_mm=cradle_xy,cradle_surface_height_range_mm=[float(upper.min()),float(upper.max())],vertical_lift_overlap_mm3=collisions,stability_scenarios=cases,stand_sha256=sha(OUT/f'{sp}-skull-stand.stl'),units='millimeter',physical_fit_verified=False)
    (OUT/'validation.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports,indent=2))
if __name__=='__main__':main()
