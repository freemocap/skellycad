from pathlib import Path
import numpy as np
import trimesh
import manifold3d as md

out = Path(__file__).resolve().parents[4] / 'generated/enclosure/r061-wide-arm-pair'
for variant in ('standard','compact'):
    for name in ('saddle-arm', 'swing-jaw'):
        path = out / variant / (name + '.stl')
        mesh = trimesh.load_mesh(path)
        if not mesh.is_volume:
            facets = md.Mesh(np.asarray(mesh.vertices, dtype=np.float32), np.asarray(mesh.faces, dtype=np.uint32), tolerance=.0001)
            facets.merge()
            repaired = md.Manifold(facets)
            assert repaired.status() == md.Error.NoError
            data = repaired.to_mesh()
            mesh = trimesh.Trimesh(np.asarray(data.vert_properties)[:, :3], np.asarray(data.tri_verts))
            mesh.export(path)
        check = trimesh.load_mesh(path)
        assert check.is_volume and len(check.split()) == 1
