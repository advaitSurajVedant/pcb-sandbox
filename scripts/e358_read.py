import json,glob,os
for b in sorted(glob.glob('runs/builder/e358/*/r*')):
    r=json.load(open(b+'/run.json'));p=json.load(open(b+'/partial.json'))
    print(b.split('/')[3][:12],b[-2:],r['opens'],r['causes'],p['score'],r['route_s'])
