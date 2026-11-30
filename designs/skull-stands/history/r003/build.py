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
GEN=ROOT/'generated/skull-stands/r003';OUT=ROOT/'releases/skull-stands/r003'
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
        # Two nickels per pocket: nominal 21.21 x 1.95 mm, 5 g each.
        # Source: [@usmintNickelSpecifications]. Clearances are design allowances.
        pockets=[(-15,0),(15,0)] if sp=='mouse' else [(-16,-14),(-16,14),(16,-14),(16,14)]
        caps=[];coins=[]
        for px,py in pockets:
            cavity=hull_sections([ring(px,py,-.1,10.9,10.9),ring(px,py,5.6,10.9,10.9)])
            seat=hull_sections([ring(px,py,-.1,11.4,11.4),ring(px,py,1.2,11.4,11.4)])
            base=base-cavity-seat
            cap=hull_sections([ring(px,py,.2,11.25,11.25),ring(px,py,1.0,11.25,11.25)])+hull_sections([ring(px,py,.9,10.8,10.8),ring(px,py,1.4,10.8,10.8)])
            caps.append(cap)
            # One closed reference cylinder represents the two touching coins.
            coins.append(hull_sections([ring(px,py,1.4,10.605,10.605),ring(px,py,5.3,10.605,10.605)]))
        cap_mesh=mesh(caps[0]);cap_mesh.apply_translation([-pockets[0][0],-pockets[0][1],-.2]);cap_mesh.export(OUT/'nickel-pocket-cap.stl')
        mesh(md.Manifold.batch_boolean(caps,md.OpType.Add)).export(GEN/f'{sp}-caps-installed.stl')
        mesh(md.Manifold.batch_boolean(coins,md.OpType.Add)).export(GEN/f'{sp}-nickel-reference.stl')
        # Smooth swept rear stem; overlapping convex segments form a continuous solid.
        t=np.linspace(0,1,25)
        centers=np.c_[-5-11*np.sin(np.pi*t),np.zeros(len(t)),thick-1+(72.5-thick+1)*t]
        upper=np.clip((t-.70)/.30,0,1);upper=upper*upper*(3-2*upper)
        centers[:,0]+=5*upper
        lower=np.clip(1-t/.48,0,1)**2
        waist=rod*(1-.18*t)
        footx,footy=(15,7) if sp=='mouse' else (19,9)
        topx,topy=(7,5.4) if sp=='mouse' else (12,9.5)
        radii_x=waist+(footx-waist)*lower+(topx-waist)*upper
        radii_y=waist+(footy-waist)*lower+(topy-waist)*upper
        rings=[ring(*c,ax,ay) for c,ax,ay in zip(centers,radii_x,radii_y)]
        (GEN/f'{sp}-stem-sections.json').write_text(json.dumps(dict(centers=centers.tolist(),radii_x=radii_x.tolist(),radii_y=radii_y.tolist(),base_height=thick),indent=2))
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
        for cap in caps:assert abs((stand^cap).volume())<1e-5
        for coin in coins:assert abs((stand^coin).volume())<1e-5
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
        reports[sp]=dict(source=str(source.relative_to(ROOT)),source_sha256=sha(source),skull_translation_mm=shift.tolist(),skull_size_mm=skull.extents.tolist(),base_size_mm=[*base_xy,thick],skull_lowest_height_mm=75,stand_size_mm=final.extents.tolist(),stand_volume_cm3=final.volume/1000,cradle_size_mm=cradle_xy,cradle_surface_height_range_mm=[float(upper.min()),float(upper.max())],vertical_lift_overlap_mm3=collisions,stability_scenarios=cases,stand_sha256=sha(OUT/f'{sp}-skull-stand.stl'),units='millimeter',physical_fit_verified=False,
            pocket_centers_mm=pockets,pocket_diameter_mm=21.8,pocket_depth_mm=5.6,cap_seat_diameter_mm=22.8,cap_seat_depth_mm=1.2,roof_thickness_mm=thick-5.6,nickels_per_pocket=2,nickel_count=len(pockets)*2,ballast_mass_g=len(pockets)*10,cap_count=len(pockets),cap_retention='Glue-in; 0.2 mm recessed bottom face; slip-fit tolerances untested',foot_dimensions_mm=[2*footx,2*footy],top_fan_dimensions_mm=[2*topx,2*topy])
    (OUT/'validation.json').write_text(json.dumps(reports,indent=2));print(json.dumps(reports,indent=2))
if __name__=='__main__':main()
