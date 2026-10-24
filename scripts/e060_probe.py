import sys,time
sys.path.insert(0,'.')
from eval import connectivity as c
t=time.time()
r=c.clusters('runs/eval/fr-keepout@v40-e11-r1/dev-v2-rs2/pcbench__AVR-ZIF-Programmer_AVR-ZIF-Prog/s0/routed.kicad_pcb')
print(time.time()-t, list(r), r['pads'][0], list(r['nets'].items())[:2], r['check'])
