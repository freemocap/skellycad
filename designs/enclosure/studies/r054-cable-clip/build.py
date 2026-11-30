"""Round-ended cable keeper derived from the original clip, dimensions in mm."""
from pathlib import Path
from zipfile import ZipFile
import math
import FreeCAD as A
import Part, Mesh, MeshPart

root=Path(__file__).resolve().parents[4]
out=root/'generated/enclosure/r054-cable-clip'
out.mkdir(parents=True,exist_ok=True)
with ZipFile(Path.home()/'Downloads/Snap joint 20x20 Aluminum profile.zip') as archive:
    source=next(n for n in archive.namelist() if n.endswith('/Clip.stl'))
    (out/'original.stl').write_bytes(archive.read(source))
surface=Part.Shape()
surface.makeShapeFromMesh(Mesh.Mesh(str(out/'original.stl')).Topology,.0001)
clip=Part.makeSolid(surface.Shells[0]).removeSplitter()
V=A.Vector
def point(radius,angle):
    a=math.radians(angle)
    return V(radius*math.cos(a),0,-20+radius*math.sin(a))

# Extend the lower lip along the existing 5 mm inside radius. The circular
# end makes a smooth lead-in from both the cable side and the outside.
r,thickness=5.,2.4
start,end=-113.,-169.
def arc(radius,a,b):
    return Part.Arc(point(radius,a),point(radius,(a+b)/2),point(radius,b)).toShape()
edges=[arc(r,start,end),Part.makeLine(point(r,end),point(r+thickness,end)),
       arc(r+thickness,end,start),Part.makeLine(point(r+thickness,start),point(r,start))]
strip=Part.Face(Part.Wire(edges)).extrude(V(0,12,0))
tip=Part.makeCylinder(thickness/2,12,point(r+thickness/2,end),V(0,1,0))
body=clip.fuse(strip.fuse(tip)).removeSplitter()
assert body.isValid() and len(body.Solids)==1
upper=clip.common(Part.makeBox(6,12,5,V(-8,0,-17)))
gap=upper.distToShape(tip)[0]
print('throat mm',gap)
assert 4<gap<6
cable=Part.makeCylinder(3,14,V(0,-1,-20),V(0,1,0))
assert body.common(cable).Volume<.0001
doc=A.newDocument('CableClip')
doc.addObject('Part::Feature','CableKeeper').Shape=body
doc.recompute()
doc.saveAs(str(out/'cable-clip.FCStd'))
A.closeDocument(doc.Name)
body.rotate(V(),V(1,0,0),90)
mesh=MeshPart.meshFromShape(Shape=body,LinearDeflection=.04,AngularDeflection=.15,Relative=False)
mesh.write(str(out/'cable-clip.stl'))
