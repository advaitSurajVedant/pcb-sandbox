import json, subprocess, re, glob

base = 'runs/eval/fr-keepout@v61-e14-c3/dev-v2-rs2/'
m = {'aleste': 'pcbench__Aleste-520EX_aleste',
     'karabas': 'pcbench__karabas-nano_karabas-nano-revB',
     'p8000': 'pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator',
     'pslab': 'pcbench__kitspace_PSLab'}
res = {}
for b, n in m.items():
    inp = 'runs/builder/e381/%s/input.kicad_pcb' % b
    r = [x for x in glob.glob(base + n + '/s0/**/*.kicad_pcb', recursive=True)
         if "stages" not in x and "fr-work" not in x and "input" not in x.split("/")[-1]]
    out = {}
    for tag, path in (('v61', r[0] if r else None),
                      ('orc', 'runs/builder/e381/%s/routed.kicad_pcb' % b)):
        if not path:
            out[tag] = None
            continue
        p = subprocess.run(['uv', 'run', 'python', 'tools/autopsy.py', 'bundles', inp, '--routed', path],
                           capture_output=True, text=True)
        mm = re.search(r'ours ([\d.]+) mm', p.stdout)
        a = subprocess.run(['uv', 'run', 'python', 'tools/autopsy.py', 'board', path, '--input', inp],
                           capture_output=True, text=True)
        try:
            o = json.JSONDecoder().raw_decode(a.stdout[a.stdout.index("{"):])[0]['opens']
        except Exception:
            o = '?'
        out[tag] = {'mm': float(mm.group(1)) if mm else p.stdout[:80], 'opens': o, 'path': path}
    res[b] = out
    print(b, {k: (v and (v['mm'], v['opens'])) for k, v in out.items()}, flush=True)
json.dump(res, open('runs/builder/e381/judge.json', 'w'), indent=1)
