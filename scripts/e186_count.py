import glob, subprocess, collections, json

D = 'runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/'
t = json.load(open('runs/e186/table.json'))
for k in t:
    d = glob.glob(D + '*' + k + '*/s0')[0]
    a = subprocess.run(['uv', 'run', 'python', 'tools/autopsy.py', 'board', d + '/routed.kicad_pcb',
                        '--input', d + '/input.kicad_pcb'], capture_output=True, text=True).stdout
    c = collections.Counter(l.split()[0] for l in a.splitlines()
                            if l.split() and l.split()[0] in ('free', 'via', 'wires', 'walled'))
    t[k]['causes'] = dict(c)
    t[k]['autopsy'] = None
    print(k, dict(c), 'left', round(t[k]['budget'] - t[k]['total']), 'fb_tried', t[k]['fb_tried'], 'fail', t[k]['fb_fail'])
json.dump(t, open('runs/e186/table.json', 'w'), indent=1)
