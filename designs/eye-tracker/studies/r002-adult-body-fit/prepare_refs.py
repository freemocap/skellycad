from pathlib import Path
import json,hashlib
import FreeCAD as A, Mesh, MeshPart
out=Path(__file__).resolve().parents[4]/'generated/eye-tracker/body-registration/r002/inputs'
out.mkdir(exist_ok=True,parents=True)
for species,variant,sel,objects in [
    ('mouse','monocular','active', ['Skull','Eye1Sclera','Eye1Cornea','Eye2Sclera','Eye2Cornea','skull_mount_Baseplate']),
    ('rat','binocular','review',['RatDesignSkull','RatLeftSclera','RatLeftCornea','RatRightSclera','RatRightCornea','Baseplate'])]:
    m=json.loads(Path(f'designs/eye-tracker/{species}/variants/{variant}/{sel}-model.json').read_text())
    expected={'mouse':'05a11e2a9a0f8900cf22ad114194bc200bb6950e501fa8e4d8d163543ab0ea9c','rat':'25a7167c54f47cdbb681aa3eefd4388bed8fd0cb812d4e657177873d73a17447'}
    assert m['native_sha256']==expected[species]
    path=Path(m['native_checkpoint']);assert hashlib.sha256(path.read_bytes()).hexdigest()==m['native_sha256']
    d=A.openDocument(str(path.resolve()))
    for key,n in zip(['bone','sclera1','cornea1','sclera2','cornea2','plate'],objects):
        o=d.getObject(n)
        if hasattr(o,'Mesh'):
            mesh=o.Mesh.copy()
            mesh.Placement=o.getGlobalPlacement()
        else:
            shape=o.Shape.copy();shape.Placement=o.getGlobalPlacement()
            mesh=MeshPart.meshFromShape(Shape=shape,LinearDeflection=.06,AngularDeflection=.18,Relative=False)
        mesh.write(str(out/f'{species}-{key}.stl'));print(n,mesh.BoundBox)
    A.closeDocument(d.Name)

