import sys, json, shutil, tempfile
from pathlib import Path
sys.path.insert(0, '.'); sys.path.insert(0, 'tools')
from eval import metrics
R = Path('runs/e143/e176-e161'); S = Path('runs/structure-freeze/dev-v2-rs2')
for b in ('kitspace_PSLab', 'wavegen_waveform-generator'):
    for k, f in (('v40', 'stages/10-pour.kicad_pcb'), ('plan', 'routed.kicad_pcb')):
        with tempfile.TemporaryDirectory() as td:
            t = Path(td)
            for x in (S / ('pcbench__' + b)).glob('input.*'):
                shutil.copyfile(x, t / x.name)
            shutil.copyfile(R / ('pcbench__' + b) / f, t / 'routed.kicad_pcb')
            o = metrics.tiers(t / 'input.kicad_pcb', t / 'routed.kicad_pcb')
        print(b[:10], k, o['T1_shorts'], o['T3_drc_errors'], o['detail'].get('error_types'), o['detail'].get('unconnected_legal'), flush=True)
