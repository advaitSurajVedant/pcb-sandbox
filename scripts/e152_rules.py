import json, glob
A = 'runs/e143/e148/pcbench__kitspace_PSLab/e148_arms/plan15/'
print(sorted(glob.glob(A + '*.kicad_pr*')), sorted(glob.glob(A + 'stages/*.kicad_pr*'))[:3])
for f in ['input.kicad_pro', 'routed.kicad_pro']:
    try:
        d = json.load(open(A + f))
    except Exception as e:
        print(f, 'ERR', e)
        continue
    cl = [(c.get('name'), c.get('clearance')) for c in d['net_settings']['classes']]
    print(f, cl, d['board']['design_settings']['rules'].get('min_clearance'))
