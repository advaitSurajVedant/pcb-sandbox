import json, glob
for f in sorted(glob.glob('runs/autopsy/fr-keepout@v68-e14-c1/dev-v2-rs2/pcbench__*.json')):
    d = json.load(open(f))
    nets = sorted(set(o['net'] for o in d['list']))
    print(d['board'][8:30], d['opens'], nets[:2], d['routed'][-30:])
try:
    import shapely
    print('shapely', shapely.__version__)
except Exception as e:
    print('no shapely', e)
