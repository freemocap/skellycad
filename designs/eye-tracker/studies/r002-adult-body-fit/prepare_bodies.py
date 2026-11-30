"""Rebuild the R001 registered input meshes from the sculpts and recorded transforms."""
from pathlib import Path
import io
import numpy as np
import trimesh as tm
from fit import REC, INPUTS, digest

INPUTS.mkdir(exist_ok=True,parents=True)
for index,key in [(3,'candidate-3'),(2,'rat')]:
    r=REC[index]['fit']
    source=Path(r['source'])
    assert digest(source)==r['sha256']
    body=tm.load_mesh(source)
    if index==3:
        body=body.simplify_quadric_decimation(face_count=42000)
        body=tm.load_mesh(io.BytesIO(body.export(file_type='ply')),file_type='ply')
    body.apply_transform(np.array(r['matrix_source_to_checkpoint_mm']))
    body.export(INPUTS/f'{key}-body.stl')
