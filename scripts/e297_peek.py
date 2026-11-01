import sys
sys.path.insert(0, 'tools')
import autopsy
b = autopsy.parse_board('runs/builder/e292/full/clock_cb2/0/placed.kicad_pcb')
print(b['pads'][:2])
n = b['nets']
print(list(n.items())[:5] if isinstance(n, dict) else n[:5])
r = b['refs']
print(list(r.items())[:3] if isinstance(r, dict) else r[:3])
