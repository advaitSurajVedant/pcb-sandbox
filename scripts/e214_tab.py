"""usage: e214_tab.py k|p <tag> : loss/bundle score of runs/builder/e214/<tag>, merged with the trunk report per bundle"""
import json, subprocess, sys
w, tag = sys.argv[1:3]
E = 'runs/builder/e209'; O = 'runs/builder/e214'
if w == 'k':
    inp = E + '/rib/input.kicad_pcb'; des = 'runs/fixtures/karabas-nano_karabas-nano-revB/raw.kicad_pcb'; plan = E + '/pcbench__karabas-nano_karabas-nano-revB/plan.json'
else:
    inp = 'runs/structure-freeze/dev-v2-rs2/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/input.kicad_pcb'
    des = 'runs/fixtures/P8000_WDC_Emulator_P8000_WDC_Emulator/raw.kicad_pcb'; plan = E + '/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator/plan.json'
r = subprocess.run(['uv', 'run', 'python', 'scripts/e213_loss.py', tag, inp, f'{O}/{tag}.kicad_pcb', des, plan, f'{O}/loss_{tag}.json'], capture_output=True, text=True)
lines = [l for l in r.stdout.split('\n') if l.strip()]
js = [l for l in lines if l.startswith('{')]
rows = [l for l in lines if l.startswith('a=')]
rep = json.load(open(f'{O}/{tag}.json'))['bundles']
open(f'{O}/{tag}.tab.txt', 'w').write(js[0] + '\n' if js else r.stderr[-500:])
for b, l in zip(rep, rows):
    open(f'{O}/{tag}.tab.txt', 'a').write(' '.join(map(str, [b['laid'], b['wires'], 'FB' if 'fallback' in b else 'tr', b.get('trunk'), b.get('shift'), b.get('trunk_mm'), b.get('ends_mm'), '|', l[:110]])) + '\n')
print(js[0][:600] if js else r.stderr[-300:])
