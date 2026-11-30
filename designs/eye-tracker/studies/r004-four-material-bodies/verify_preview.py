"""Read back the delivered 3MF parts, check visible eye colors and render them."""
from package import *
from PIL import Image, ImageDraw
from review import projected, colors, font

def read_parts(path):
    parts={}
    with zipfile.ZipFile(path) as archive, archive.open('3D/3dmodel.model') as f:
        for event,e in ET.iterparse(f,events=('start','end')):
            tag=e.tag.split('}')[-1]
            if event=='start':
                if tag=='model':assert e.get('unit')=='millimeter'
                if tag=='mesh': vertices=[];faces=[]
            else:
                if tag=='vertex':vertices.append(tuple(float(e.get(k)) for k in 'xyz'))
                elif tag=='triangle':faces.append(tuple(int(e.get(k)) for k in ('v1','v2','v3')))
                elif tag=='mesh':
                    m=tm.Trimesh(vertices,faces,process=False)
                    assert m.is_watertight and m.is_winding_consistent
                    parts[NAMES[len(parts)]]=m
                e.clear()
    assert len(parts)==4
    return parts

def check_eye(meshes,center,axis,rad):
    across=np.cross(axis,[0,0,1]);across/=np.linalg.norm(across)
    # Central ray and two rays in the exposed white annulus.
    points=center+np.array([0,1.34,-1.34])[:,None]*rad*across+12*axis
    heights=np.full((3,4),-np.inf)
    for i,name in enumerate(NAMES):
        pos,idx,_=meshes[name].ray.intersects_location(points,np.tile(-axis,(3,1)))
        if len(pos):np.maximum.at(heights[:,i],idx,(pos-center)@axis)
    hits=np.argmax(heights,axis=1).tolist()
    assert hits==[3,2,2],hits
    return hits

def main():
    canvas=Image.new('RGB',(1280,706),'white');d=ImageDraw.Draw(canvas)
    colors.update({k:tuple(bytes.fromhex(c[1:])) for k,c in zip(NAMES,COLORS)})
    for row,(sp,i,label) in enumerate([('mouse',3,'Topo di Strada'),('rat',2,'Street rat')]):
        record=json.loads((OUT/f'{sp}-validation.json').read_text())
        meshes=read_parts(OUT/record['filename'])
        shift=np.array(record['placement_shift']);R=np.array(record['placement_rotation'])
        for m in meshes.values():m.vertices=(m.vertices-shift)@R
        rad=record['pupil_diameter_mm']/2
        eyes=eye_frames(sp)
        for c,a in eyes:check_eye(meshes,c,a,rad)
        for k,m in list(meshes.items()):
            if len(m.faces)>75000:meshes[k]=m.simplify_quadric_decimation(face_count=75000)
        pose=np.array(REC[i]['fit']['matrix_source_to_checkpoint_mm'])[:3,:3]/REC[i]['fit']['mm_per_source_unit']
        up=pose[:,2];side=pose[:,0];c,a=eyes[0]
        frame=tm.creation.icosphere(radius=rad*4);frame.apply_translation(c);meshes['eye frame']=frame
        y=row*353;d.text((15,y+4),label,font=font(23),fill='#243441')
        d.text((862,y+4),f'Eye detail   ·   {rad*2:g} mm pupil',font=font(20),fill='#243441')
        canvas.paste(projected(meshes,NAMES,side-.3*pose[:,1]+.17*up,up,NAMES,850,310),(0,y+39))
        canvas.paste(projected(meshes,NAMES,a,up,['eye frame'],430,310),(850,y+39))
    canvas.save(OUT/'four-material-preview.png')
if __name__=='__main__':main()

