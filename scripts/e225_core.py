import glob
import json

for f in sorted(glob.glob('runs/builder/e225/*/F/core.json')):
    d = json.load(open(f))
    print(f.split('/')[3][9:25], {k: (v if not isinstance(v, (list, dict)) else len(v)) for k, v in d.items() if k != 'params'})
    for k, v in d.items():
        if isinstance(v, list) and v:
            print('  ', k, json.dumps(v[0])[:240])
            break
