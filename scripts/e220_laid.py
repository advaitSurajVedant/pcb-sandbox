import json, glob, os
for f in sorted(glob.glob('runs/builder/e220/*_rep.json')):
    s = json.load(open(f))['summary']
    print(os.path.basename(f), s['wires_laid'], '/', s['wires_planned'])
