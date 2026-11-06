import json, subprocess, re, glob
base = 'runs/eval/fr-keepout@v61-e14-c3/dev-v2-rs2/'
m = {'karabas': 'pcbench__karabas-nano_karabas-nano-revB', 'srambo': 'pcbench__srambo_1_srambo_1'}


def meas(inp, path):
    p = subprocess.run(['uv', 'run', 'python', 'tools/autopsy.py', 'bundles', inp, '--routed', path],
                       capture_output=True, text=True)
    mm = re.search(r'ours ([\d.]+) mm', p.stdout)
    left = ' '.join(l.split('|')[0] for l in p.stdout.splitlines()[1:])
    rows = sum(int(x) for x in re.findall(r'\((\d+) in rows\)', left))
    tot = sum(int(x) for x in re.findall(r'(\d+) vias \(', left))
    a = subprocess.run(['uv', 'run', 'python', 'tools/autopsy.py', 'board', path, '--input', inp],
                       capture_output=True, text=True)
    try:
        o = json.JSONDecoder().raw_decode(a.stdout[a.stdout.index('{'):])[0]['opens']
    except Exception:
        o = '?'
    return {'mm': float(mm.group(1)) if mm else None, 'rows': rows, 'bus_vias': tot, 'opens': o}


res = {}
for b, n in m.items():
    inp = 'runs/builder/e383/run/%s/input.kicad_pcb' % b
    r = [x for x in glob.glob(base + n + '/s*/**/*.kicad_pcb', recursive=True)
         if 'stages' not in x and 'fr-work' not in x and 'input' not in x.split('/')[-1]]
    res[b] = {'v61': dict(meas(inp, r[0]), path=r[0]) if r else None,
              'e383': meas(inp, 'runs/builder/e383/run/%s/routed.kicad_pcb' % b)}
    print(b, res[b], flush=True)
json.dump(res, open('runs/builder/e383/judge.json', 'w'), indent=1)
