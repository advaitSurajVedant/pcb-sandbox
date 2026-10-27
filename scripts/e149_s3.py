import json, subprocess, collections, re, sys
from pathlib import Path
sys.path.insert(0, '.')
from eval import drc, metrics
R = {"kitspace_PSLab": 30, "kitspace_120-channel-test-board": 40, "karabas-nano_karabas-nano-revB": 40,
     "OpenHardwareExG_Shield_OpenHardwareExG_Shield": 24}
out = {}
for n, bar in R.items():
    d = Path('runs/e143/e149/pcbench__' + n)
    txt = subprocess.run(['python3', 'tools/autopsy.py', 'board', str(d / 'routed.kicad_pcb'), '--input',
                          str(d / 'input.kicad_pcb')], capture_output=True, text=True).stdout
    a = json.loads(txt[:txt.index('\n}\n') + 2])
    inp = d / 'fr-work/input.kicad_pcb'
    r = drc.run(d / 'routed.kicad_pcb', rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    vs = [v for v in r['report'].get('violations') or [] if metrics._is_error(v)]
    c = collections.Counter(v['type'] for v in vs)
    nets = set()
    for v in vs:
        if v['type'] == 'clearance':
            for it in v.get('items', []):
                m = re.search(r'\[([^\]]+)\]', it.get('description', ''))
                if m:
                    nets.add(m.group(1))
    lg = json.load(open(d / 'log.json'))
    e = lg.get('e136', {}).get('e140', {})
    conns = lg.get('e136', {}).get('connections', 1)
    out[n] = dict(opens=a['opens'], classes=a['classes'], partial=a['live']['score'], bar=bar, drc=dict(c),
                  clear_nets=len(nets), opens_with_clear_nets=a['opens'] + len(nets),
                  shorts=c.get('shorting_items', 0), takeback=e, take_share=e.get('planned_connections_removed', 0) / conns)
json.dump(out, open('runs/builder/e149/s3.json', 'w'), indent=1)
for k, v in out.items():
    print(k, v['opens'], v['partial'], v['drc'], v['clear_nets'], round(v['take_share'], 2))
