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
GEN=ROOT/'generated/skull-stands/r008';OUT=ROOT/'releases/skull-stands/r008'
GEN.mkdir(parents=True,exist_ok=True);OUT.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sphere(c,r):
    m=tm.creation.icosphere(subdivisions=2,radius=r);m.apply_translation(c);return solid(m)
def hull_sections(points):return solid(tm.convex.convex_hull(np.vstack(points)))
def ring(x,y,z,rx,ry):
    a=np.linspace(0,2*np.pi,96,endpoint=False)
    return np.c_[x+rx*np.cos(a),y+ry*np.sin(a),np.full(len(a),z)]

# R008 derives from the preserved R003 parts without changing skull/cradle fit.
BASELINE=ROOT/'generated/skull-stands/r003'
angle=np.radians(0)
axis=np.array([-np.sin(angle),0,np.cos(angle)])
u=np.array([np.cos(angle),0,np.sin(angle)]);v=np.array([0,1,0])
origin=np.array([-8,0,3.0]) # screw under-head bearing plane

def local(points):
    return np.asarray(points)@np.array([u,v,axis])+origin

def box(lo,hi,transform=False):
    pts=np.array([[x,y,z] for x in [lo[0],hi[0]] for y in [lo[1],hi[1]] for z in [lo[2],hi[2]]])
    return hull_sections([local(pts) if transform else pts])

def cylinder(radius,start,end):
    return hull_sections([local(ring(0,0,start,radius,radius)),local(ring(0,0,end,radius,radius))])

def export(s,path):
    m=mesh(s.simplify(0.0001));assert m.is_watertight and m.is_winding_consistent
    m.export(path)
    check=tm.load_mesh(path);assert check.is_watertight and check.is_winding_consistent, str(path)
    return dict(sha256=sha(path),volume_mm3=m.volume,components=len(s.decompose()))

def main():
    import shutil
    report={}
    for sp,thick in [('mouse',8),('rat',9)]:
        parts={name:solid(tm.load_mesh(BASELINE/f'{sp}-{name}.stl')) for name in ['base','stem','cradle']}
        # Four-mm-deep full-foot socket; retain 2.4 mm above nickel cavity roofs.
        rx,ry=(33,26) if sp=='mouse' else (44,34)
        base=hull_sections([ring(0,0,0,rx-1,ry-1),ring(0,0,1,rx,ry),ring(0,0,10.5,rx,ry),ring(0,0,12,rx-1.5,ry-1.5)])
        pockets=[(0,-13),(0,13)] if sp=='mouse' else [(-16,-14),(-16,14),(16,-14),(16,14)]
        for cx,cy in pockets:
            base=base-hull_sections([ring(cx,cy,-.1,10.9,10.9),ring(cx,cy,5.6,10.9,10.9)])-hull_sections([ring(cx,cy,-.1,11.4,11.4),ring(cx,cy,1.2,11.4,11.4)])
        # Interpolate the preserved swept stem section at the new base-top Z=12.
        section=json.loads((BASELINE/f'{sp}-stem-sections.json').read_text())
        centers=np.array(section['centers']);z=centers[:,2]
        cx=float(np.interp(12,z,centers[:,0]));fx=float(np.interp(12,z,section['radii_x']));fy=float(np.interp(12,z,section['radii_y']))
        fx+=.10;fy+=.10 # Avoid coincident swept-section edges at the union. 
        foot=hull_sections([ring(cx,0,8,fx,fy),ring(cx,0,12.2,fx,fy)])
        socket=hull_sections([ring(cx,0,8,fx+.25,fy+.25),ring(cx,0,12.5,fx+.25,fy+.25)])
        base=base-socket
        stem=((parts['stem']+parts['cradle'])-box([-100,-100,-10],[100,100,12]))+foot
        # M2.5 socket cap envelope 4.5 x 2.5; nut 5 AF x 2 mm.
        # [@westfieldM25Nut; @westfieldSocketCapDimensions]
        bore=cylinder(1.5,-10,12.7)
        headseat=cylinder(2.7,-10,0)
        base=base-bore-headseat
        # Side-loading rectangular channel: flats prevent nut rotation.
        # 5.30 wide x 2.30 high; nut bears at s=8.5 under tightening.
        slot=box([-2.65,-3.1,8.5],[2.65,30,10.8],True)
        # Teardrop crown faces +Y (print-up), avoiding a round horizontal bore roof.
        crown=hull_sections([local(np.array([[-1.06066,1.06066,z],[1.06066,1.06066,z],[0,2.12132,z]])) for z in [-10,12.7]])
        stem=stem-bore-crown-slot
        # Visible front face above the joint must retain the original surface.
        front=box([-3,-40,14],[40,40,30])
        assert abs(((parts['stem']^front)-(stem^front)).volume())<1e-5
        assert not stem.ray_cast([-8,40,12.5],[-8,0,12.5])
        screw=cylinder(1.25,-.1,12)+cylinder(2.25,-2.5,0)
        # Visual socket recess, 2 mm across flats; threads represented by envelope.
        a=np.arange(6)*np.pi/3+np.pi/6
        def hexpart(af,z0,z1):
            r=af/np.sqrt(3)
            return hull_sections([local(np.c_[r*np.cos(a),r*np.sin(a),np.full(6,z)]) for z in [z0,z1]])
        screw=screw-hexpart(2,-2.6,-1.2)
        nut=hexpart(5,8.5,10.5)-cylinder(1.25,8.4,10.6)
        assembly=base+stem
        ballast={}
        for name in ['caps-installed','nickel-reference']:
            m=tm.load_mesh(BASELINE/f'{sp}-{name}.stl')
            if sp=='mouse':
                chunks=[]
                for component in m.split():
                    old=component.centroid[0]
                    component.apply_translation([-old,13 if old>0 else -13,0]);chunks.append(component)
                m=tm.util.concatenate(chunks)
            ballast[name]=solid(m)
            export(ballast[name],GEN/f'{sp}-{name}.stl')
        overlaps={}
        for name,item in [('screw',screw),('nut',nut),('caps',ballast['caps-installed']),('coins',ballast['nickel-reference'])]:
            overlaps[name]=(assembly^item).volume()
            assert abs(overlaps[name])<1e-5,(sp,name,overlaps[name])
        assert abs((base^stem).volume())<1e-5
        assert len(base.decompose())==len(stem.decompose())==1
        lifts=[(base^stem.translate([0,0,z])).volume() for z in [0,.25,.5,1,2,3,4,10]]
        assert max(lifts)<1e-5
        nut_slide=[(stem^nut.translate([0,y,0])).volume() for y in [0,.5,1,2,3,5,10,20,30]]
        assert max(nut_slide)<1e-5
        files={}
        for name,item in [('base',base),('stem',stem)]:
            export(item,GEN/f'{sp}-{name}.stl')
            printed=mesh(item)
            if name=='stem':
                printed.apply_transform(tm.transformations.rotation_matrix(np.pi/2,[1,0,0]))
            printed.apply_translation([0,0,-printed.bounds[0,2]])
            files[name]=export(solid(printed),OUT/f'{sp}-{name}.stl')
        for name,item in [('assembly-reference',assembly),('screw-reference',screw),('nut-reference',nut)]:export(item,GEN/f'{sp}-{name}.stl')
        for name in ['skull-display','cradle']:
            shutil.copy2(BASELINE/f'{sp}-{name}.stl',GEN/f'{sp}-{name}.stl')
        # Cutaway used in the dimensioned joint preview, y <= 0.
        half=box([-100,-100,-10],[100,0,120])
        for name,item in [('base',base),('stem',stem)]:export(item^half,GEN/f'{sp}-{name}-section.stl')
        nut_area=(stem^nut.translate((-axis*.01).tolist())).volume()/.01
        head_area=(base^screw.translate((axis*.01).tolist())).volume()/.01
        assert nut_area>12 and head_area>8
        report[sp]=dict(nut_bearing_area_approx_mm2=nut_area,head_bearing_area_approx_mm2=head_area,hardware_lowest_z_mm=float(mesh(screw).bounds[0,2]),baseline_part_sha256={name:sha(BASELINE/f'{sp}-{name}.stl') for name in parts},units='millimeter',parent_revision='r003',files=files,
            stem_print_rotation_about_x_deg=90,nut_opening_print_direction=[0,0,1],screw='M2.5 x 12 mm socket cap; 12 mm measured under head',
            screw_axis=axis.tolist(),screw_bearing_origin_mm=origin.tolist(),
            screw_angle_from_vertical_deg=0,screw_clearance_diameter_mm=3,
            head_recess_diameter_mm=5.4,nut_nominal_af_mm=5,nut_nominal_thickness_mm=2,
            nut_loading_direction='side (+Y), upward in exported print orientation',nut_slot_width_mm=5.3,nut_slot_height_mm=2.3,nut_bottom_above_table_mm=11.5,nut_bottom_above_base_mm=-.5,
            nominal_thread_engagement_mm=2,nominal_tip_beyond_nut_mm=1.5,
            base_height_mm=12,foot_insertion_depth_mm=4,pocket_floor_z_mm=8,pocket_side_clearance_mm=.25,foot_size_mm=[2*fx,2*fy],nickel_roof_below_socket_mm=2.4,
            hardware_and_ballast_overlap_mm3=overlaps,stem_lift_overlap_mm3=lifts,nut_slide_overlap_mm3=nut_slide,
            physical_fit_verified=False,analysis_scope='R003 clamped-stem FEA does not validate this detachable joint')
    shutil.copy2(ROOT/'releases/skull-stands/r003/nickel-pocket-cap.stl',OUT/'nickel-pocket-cap.stl')
    (OUT/'validation.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()





