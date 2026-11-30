"""Transparent-body reference overlays from the actual print and skull meshes."""
from pathlib import Path
import sys,json
import numpy as np
import trimesh as tm
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'r004-four-material-bodies'))
import package as pack
from verify_preview import read_parts
from review import projected,font,colors
OUT=ROOT/'generated/eye-tracker/body-registration/r010'
OUT.mkdir(parents=True,exist_ok=True)
colors.update(body=(150,165,178),bone=(218,155,65),plate=(213,53,50),eyes=(55,179,199),pupils=(15,38,48))

def overlay(meshes,camera,up,frame,w,h):
    shell=projected(meshes,['body'],camera,up,frame,w,h,.93)
    inner=projected(meshes,['bone','eyes','pupils','plate'],camera,up,frame,w,h,.93)
    return Image.blend(shell,inner,.78)

def main():
    provenance={}
    for sp,idx in [('rat',2),('mouse',3)]:
        variant='binocular' if sp=='rat' else 'monocular'
        selected='review' if sp=='rat' else 'active'
        manifest=json.loads((ROOT/f'designs/eye-tracker/{sp}/variants/{variant}/{selected}-model.json').read_text())
        assert pack.sha(ROOT/manifest['native_checkpoint'])==manifest['native_sha256']
        r=pack.REC[idx]['fit'];pose=np.array(r['matrix_source_to_checkpoint_mm']);pose[:3,:3]/=r['mm_per_source_unit']
        inv=np.linalg.inv(pose)
        skull=tm.load_mesh(ROOT/f'generated/eye-tracker/body-registration/r002/inputs/{sp}-bone.stl')
        if sp=='rat':
            record=json.loads((ROOT/'releases/eye-tracker/full-body/r009/validation.json').read_text())
            assert pack.sha(ROOT/'releases/eye-tracker/full-body/r009'/record['filename'])==record['sha256']
            parts=[tm.load_mesh(ROOT/f'generated/eye-tracker/body-registration/r009/local-part-{i}.ply') for i in range(4)]
            skull.apply_translation(record['skull_reference_translation_world_mm'])
            status='Rat R009 | translated skull reference; fit not validated'
            length=190
        else:
            record=json.loads((ROOT/'releases/eye-tracker/full-body/r004/mouse-validation.json').read_text())
            assert pack.sha(ROOT/'releases/eye-tracker/full-body/r004'/record['filename'])==record['sha256']
            parts=list(read_parts(ROOT/'releases/eye-tracker/full-body/r004'/record['filename']).values())
            for m in parts:
                m.vertices=(m.vertices-np.array(record['placement_shift']))@np.array(record['placement_rotation'])
                m.apply_transform(inv)
            status='Mouse R004 | existing registered skull alignment'
            length=86
        skull.apply_transform(inv)
        meshes=dict(zip(['body','plate','eyes','pupils'],parts));meshes['bone']=skull
        # Bounds proxy includes the entire skull, eyes, plate and nose for head views.
        v=parts[0].vertices
        head_end=max(skull.bounds[1,1],parts[1].bounds[1,1])+4
        headpoints=np.vstack([v[v[:,1]<head_end],skull.vertices,parts[1].vertices])
        meshes['headframe']=tm.convex.convex_hull(headpoints)
        im=Image.new('RGB',(1500,1080),'#f5f5f2');d=ImageDraw.Draw(im)
        im.paste(overlay(meshes,np.array([1.,0.,0.]),np.array([0.,0.,1.]),['body','plate'],1500,440),(0,65))
        im.paste(overlay(meshes,np.array([1.,0.,0.]),np.array([0.,0.,1.]),['headframe'],750,470),(0,560))
        im.paste(overlay(meshes,np.array([0.,0.,1.]),np.array([0.,1.,0.]),['headframe'],750,470),(750,560))
        d.text((25,12),status,font=font(29),fill='#253746')
        d.text((25,50),f'Full animal | {length} mm nose to tail root',font=font(20),fill='#253746')
        d.text((25,525),'Head profile',font=font(26),fill='#253746')
        d.text((775,525),'Head from above',font=font(26),fill='#253746')
        d.text((25,1040),'Gold: skull   Cyan: printed eyes   Red: plate   Pale gray: skin | CAD transparency overlay, not a radiograph',font=font(21),fill='#253746')
        im.save(OUT/f'{sp}-skull-overlay.png')
        provenance[sp]=dict(print_sha256=record['sha256'],skull_checkpoint=manifest['native_checkpoint'],skull_checkpoint_sha256=manifest['native_sha256'],skull_mesh_sha256=pack.sha(ROOT/f'generated/eye-tracker/body-registration/r002/inputs/{sp}-bone.stl'),skull_translation_world_mm=record.get('skull_reference_translation_world_mm',[0,0,0]),geometry_modified=False,body_opacity=.22,status=status)
    (OUT/'provenance.json').write_text(json.dumps(provenance,indent=2))
if __name__=='__main__':main()
