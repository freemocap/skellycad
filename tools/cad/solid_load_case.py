"""Run a quadratic-tetrahedron linear elastic load case on a FreeCAD STEP solid."""
import argparse
import json
import subprocess
from pathlib import Path

import numpy as np


def region(points, bounds):
    lo, hi = np.asarray(bounds).reshape(2, 3)
    return np.all((points >= lo) & (points <= hi), axis=1)


def run(step, config, binaries, output, size):
    output.mkdir(parents=True, exist_ok=True)
    subprocess.run([str(binaries / 'gmsh.exe'), str(step), '-3', '-order', '2',
                    '-setnumber', 'Mesh.SecondOrderLinear', '1', '-clmax', str(size), '-format', 'msh2', '-o', 'arm.msh',
                    '-v', '2'], cwd=output, check=True)
    lines = (output / 'arm.msh').read_text().splitlines()
    start = lines.index('$Nodes') + 2
    nodes = np.loadtxt(lines[start:lines.index('$EndNodes')])
    ids = nodes[:, 0].astype(int)
    points = nodes[:, 1:]
    elements = []
    for line in lines[lines.index('$Elements') + 2:lines.index('$EndElements')]:
        values = list(map(int, line.split()))
        if values[1] == 11:
            conn = values[3 + values[2]:]
            # Gmsh and Abaqus/CalculiX exchange the last two midside nodes.
            conn[-2], conn[-1] = conn[-1], conn[-2]
            elements.append([values[0], *conn])
    used = np.isin(ids, np.unique(np.asarray(elements)[:, 1:]))
    def select(key):
        mask = np.logical_or.reduce([region(points, b) for b in config[key]])
        return ids[used & mask]
    fixed, loaded = select('fixed_boxes_mm'), select('load_boxes_mm')
    if min(len(fixed), len(loaded)) < 3 or np.intersect1d(fixed, loaded).size:
        raise ValueError('Check fixture and load selections')
    force = np.array(config.get('force_N', [0,0,config.get('force_z_N',0)]), dtype=float)
    moment = np.array(config.get('moment_Nmm', [0,0,0]), dtype=float)
    offsets = points[np.isin(ids,loaded)] - points[np.isin(ids,loaded)].mean(axis=0)
    inertia = np.eye(3)*np.sum(offsets**2) - offsets.T @ offsets
    nodal_forces = force/len(loaded) + np.cross(np.linalg.solve(inertia,moment), offsets)
    assert np.allclose(np.cross(offsets,nodal_forces).sum(axis=0),moment)

    model = ['*NODE', *[f'{int(i)},{x:.10g},{y:.10g},{z:.10g}' for i,x,y,z in nodes[used]],
             '*ELEMENT, TYPE=C3D10, ELSET=ARM',
             *[','.join(map(str, e)) for e in elements],
             '*MATERIAL, NAME=PRINT', '*ELASTIC',
             f"{config['E_MPa']},{config['poisson']}",
             '*SOLID SECTION, ELSET=ARM, MATERIAL=PRINT', '*BOUNDARY',
             *[f'{i},1,3' for i in fixed], '*STEP', '*STATIC', '*CLOAD',
             *[f'{i},{axis},{value:.10g}' for i,xyz in zip(loaded,nodal_forces) for axis,value in enumerate(xyz,1) if abs(value)>1e-14],
             '*NODE FILE','U','*EL FILE','S,E,ENER','*NODE PRINT, NSET=NLOAD','U',
             '*NODE PRINT, NSET=NFIX','RF','*END STEP']
    for name, group in [('NLOAD',loaded),('NFIX',fixed)]:
        idx = model.index('*BOUNDARY')
        model[idx:idx] = [f'*NSET,NSET={name}', *map(str,group)]
    (output/'arm.inp').write_text('\n'.join(model)+'\n')
    with (output/'solver.log').open('w') as log:
        subprocess.run([str(binaries/'ccx.exe'), 'arm'], cwd=output, stdout=log,
                       stderr=subprocess.STDOUT, check=True)
    result = (output/'arm.dat').read_text().splitlines()
    def vector_block(label):
        index = next(i for i,l in enumerate(result) if label in l.lower())
        rows = []
        for l in result[index+1:]:
            if not l.strip():
                if rows: break
                continue
            rows.append([float(a) for a in l.split()[1:]])
        return np.array(rows)
    displacement = vector_block('displacements')
    reactions = vector_block('forces')
    reaction = reactions.sum(axis=0)
    if not np.allclose(reaction,-force,rtol=.001,atol=.001):
        raise ValueError(f'Reaction {reaction}')
    report = dict(tetrahedra=len(elements),fixture_nodes=len(fixed),load_nodes=len(loaded),
                  mean_load_uz_mm=displacement[:,2].mean(),mean_u_mm=displacement.mean(axis=0).tolist(),
                  strain_energy_Nmm=float((nodal_forces*displacement).sum()/2),
                  reaction_z_N=reaction[2],mesh_size_mm=size,case=config)
    (output/'result.json').write_text(json.dumps(report,indent=2))


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('step','case','binaries','output'): p.add_argument(arg,type=Path)
    p.add_argument('--size',type=float,default=3)
    a=p.parse_args()
    run(a.step.resolve(),json.loads(a.case.read_text()),a.binaries.resolve(),a.output.resolve(),a.size)

