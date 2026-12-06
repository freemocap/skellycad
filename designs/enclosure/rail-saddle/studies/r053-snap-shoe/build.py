"""Build the detachable shoe around the supplied snap pin. All lengths in mm."""
import math
from pathlib import Path

from zipfile import ZipFile
import FreeCAD as App
import Mesh
import Part

V = App.Vector
root = Path(__file__).resolve().parents[4]
out = root / "generated/enclosure/r053-snap-shoe"
out.mkdir(parents=True, exist_ok=True)
archive = Path.home() / "Downloads/Snap joint 20x20 Aluminum profile.zip"

def box(x,y,z,w,d,h):
    return Part.makeBox(w,d,h,V(x,y,z))

def solid_from_stl(path):
    shell = Part.Shape()
    shell.makeShapeFromMesh(Mesh.Mesh(str(path)).Topology, .0001)
    return Part.makeSolid(shell.Shells[0]).removeSplitter()

def cross_section(points, offset, direction):
    polygon = [V(*p)+offset for p in points]
    return Part.Face(Part.makePolygon(polygon+[polygon[0]])).extrude(direction)

with ZipFile(archive) as files:
    def component(name):
        entry = next(n for n in files.namelist() if n.endswith("/"+name))
        p = out/name
        p.write_bytes(files.read(entry))
        return solid_from_stl(p)
    pin = component("Pin.stl")
    clip = component("Clip.stl")

# In shoe coordinates the pin projects below the deck. The original pin
# shoulders, neck and barrel come directly from the supplied mesh.
def align(s):
    s.translate(V(7,-6,20))
    s.rotate(V(),V(0,1,0),90)
    return s
pin, clip = align(pin), align(clip)
body = box(-13,-16,1.8,29.5,32,9)
body = body.makeFillet(1.5,[e for e in body.Edges if e.BoundBox.ZLength>8.99])
body = body.fuse(pin)
# Keep the rail clip centered axially on the pin with two retaining cheeks.
for y in (-8.5,6.5):
    body=body.fuse(box(-6,y,-5,12,2,7))
# Duplicate the R052 plate fit and bolt-to-foot spacing. Insertion from +Y.
stations=[(-10,17.8),(-4,18.28),(16.5,18.608)]
outline=[(w/2,y,0) for y,w in stations]+[(-w/2,y,0) for y,w in reversed(stations)]
body=body.cut(cross_section(outline,V(0,0,7),V(0,0,1.2)))
body=body.cut(box(-6.75,-10,8.19,13.5,27,4))
axis=V(1,0,0)
center=V(-13,10.95,7.45)
body=body.cut(Part.makeCylinder(1.35,30,center,axis))
body=body.cut(Part.makeCylinder(2.45,2.6,center,axis))
# Front-fed captured M2.5 nut, 5 mm across flats, with bearing walls.
r=5.4/math.sqrt(3)
hexagon=[(0,r*math.cos(i*math.pi/3),r*math.sin(i*math.pi/3)) for i in range(6)]
trap=cross_section(hexagon,V(12,10.95,7.45),V(2.4,0,0))
body=body.cut(trap.fuse(box(12,10.95,4.75,2.4,7,5.4))).removeSplitter()
assert body.isValid() and len(body.Solids)==1
original_overlap=clip.common(pin).Volume
assembled_overlap=clip.common(body).Volume
assert abs(assembled_overlap-original_overlap)<.001,(assembled_overlap,original_overlap)
print("Original snap overlap, assembled overlap (mm3)",original_overlap,assembled_overlap)
doc=App.newDocument("SnapShoe")
for name,shape in [("DetachableShoe",body),("OriginalClipReference",clip)]:
    doc.addObject("Part::Feature",name).Shape=shape
doc.recompute()
doc.saveAs(str(out/"snap-shoe.FCStd"))
# Print on the long end face opposite the shoe entrance.
printable=body.copy()
printable.rotate(V(),V(1,0,0),90)
printable.translate(V(0,0,-printable.BoundBox.ZMin))
printable.exportStl(str(out/"snap-shoe.stl"))
body.exportStl(str(out/"adapter-view.stl"))
clip.exportStl(str(out/"clip-view.stl"))
App.closeDocument(doc.Name)


