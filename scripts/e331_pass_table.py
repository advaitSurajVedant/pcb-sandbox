import json,glob
for f in sorted(glob.glob('runs/builder/e331/pass/*/*/*/run.json')):
    d=json.load(open(f));c=d['causes']
    print(d['board'],d['cost'],d['rep'],d['exit'],'opens',d['opens'],'f/v/w/wl',c['free'],c['via'],c['wires'],c['walled'],'vias',d['vias'],'sh',d['shorts'],d['score'],int(d['route_s']))
