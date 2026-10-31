import importlib.util, sys
from pathlib import Path
ROOT=Path('/home/advait/pcb-sandbox')
spec=importlib.util.spec_from_file_location("autopsy",ROOT/"tools/autopsy.py");ap=importlib.util.module_from_spec(spec);sys.modules["autopsy"]=ap;spec.loader.exec_module(ap)
name="pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"
d=ROOT/"runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2"/name/"s0"
inp=d/"input.kicad_pcb"
des=ap._designer(ROOT,name); print(des)
bi=ap.parse_board(inp); seg=ap.ratsnest(bi,max_pads=5000)
bs=ap.find_bundles(bi,str(inp),seg)
b=[x for x in bs if x['a']=='D1' and x['b']=='X4'][0]
print(b['nets'][:4],b['pitch_a'],b['pitch_b'])
dd=ap.parse_board(des); db=ap._segs_by_net(dd); ob=ap._segs_by_net(ap.parse_board(d/"routed.kicad_pcb"))
print(len(db),len(ob),list(db)[:5])
for n in b['nets'][:4]: print(n,len(db.get(n) or []),len(ob.get(n) or []))
print(len(dd['tracks']), [n for n in dd['nets'] if 'PA0' in n or 'PA1' in n])
print([n for n in bi['nets'] if 'PA0' in n])
