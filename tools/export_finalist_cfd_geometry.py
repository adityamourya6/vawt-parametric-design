"""CFD geometry for each finalist, exactly as the automated Fluent pipeline builds it (aero/fluent3d_finalists.py).

For every finalist: blades lofted through its 17 accepted sections (sharp trailing edge), then the two fluid bodies
of the sliding-mesh domain (rotor cylinder radius 1.5R, y from -c to H+c, minus the blades; stator box
x -10R..+20R, y -3H..+4H, z -10R..+10R, minus the cylinder), written as one STEP in millimetres.
Writes output/rotor_validation/finalists/<name>/geometry/<name>_domain_sharp.step (+ .json with the sizes).
The automated run reuses these files. Usage: python tools/export_finalist_cfd_geometry.py
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from aero import fluent3d_queue as fq                              # noqa: E402
from aero import rotor3d_geometry as rg                            # noqa: E402

D = ROOT/'output/rotor_validation/finalists'


def main():
    fin = json.loads((D/'finalists.json').read_text())['finalists']
    for f in fin:
        name, folder = f['name'], D/f['name']
        fq.SECTIONS = rg.SECTIONS = folder/'sections'
        fq.SECTIONS.mkdir(parents=True, exist_ok=True)
        if not (fq.SECTIONS/f'{name}.json').exists():
            shutil.copyfile(ROOT/f['sections'], fq.SECTIONS/f'{name}.json')
        step = folder/'geometry'/f'{name}_domain_sharp.step'
        R, H, chord = fq.dims(name)
        if not step.exists():
            info = rg.build_domain(rg.design_blades(name, sharp=True), str(step), R, H, chord, sharp=True)
            info.update(R_m=R, H_m=H, max_chord_m=chord, blades=f['blade_count'])
            (folder/'geometry'/f'{name}_domain_sharp.json').write_text(json.dumps(info, indent=1, default=str)+'\n')
        print(name, f"R={R:.4f} H={H:.3f} chord={chord:.4f}", step.stat().st_size//1024, 'kB', flush=True)


if __name__ == '__main__':
    main()
