import sys, importlib.util
from pathlib import Path
s = importlib.util.spec_from_file_location('autopsy', 'tools/autopsy.py'); a = importlib.util.module_from_spec(s); sys.modules['autopsy']=a; s.loader.exec_module(a)
sd = Path('runs/eval/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__Aleste-520EX_aleste/s0')
for p in ('fr-work/p2-out-0.kicad_pcb','fr-work/p2-out-1.kicad_pcb','fr-work/p2-out-2.kicad_pcb','routed.kicad_pcb'):
    t = a.read(sd/p); print(p, len(t), a.sexpr(t)[:1] if True else 0)
