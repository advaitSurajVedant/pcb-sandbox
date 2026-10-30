import glob
import json

for f in sorted(glob.glob('runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/*.json')):
    if any(k in f for k in ('PSLab', '120-channel', 'Aleste')):
        d = json.load(open(f))
        print(f.split('__')[-1], d['runtime_s'], d['opens'], d['classes'])
