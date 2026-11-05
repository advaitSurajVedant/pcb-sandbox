import sys, importlib.util
from pathlib import Path
ROOT=Path('/home/advait/pcb-sandbox')
spec=importlib.util.spec_from_file_location('autopsy',ROOT/'tools/autopsy.py'); a=importlib.util.module_from_spec(spec); sys.modules['autopsy']=a; spec.loader.exec_module(a)
n='pcbench__kitspace_PSLab'; inp=str(ROOT/'runs/eval/fr-keepout@v61-e14-c2/dev-v2-rs2'/n/'s0/input.kicad_pcb')
bi=a.parse_board(Path(inp)); bl=a.find_bundles(bi,inp,a.ratsnest(bi,max_pads=5000))
des=a._designer(ROOT,n); print(des)
db=a._segs_by_net(a.parse_board(des))
for b in bl: print(b['nets'], b['pitch_a'], b['pitch_b'], [len(db.get(x) or []) for x in b['nets']])
