import json, glob

D = 'runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/'
rows = []
for f in sorted(glob.glob(D + 'pcbench__*.json')):
    d = json.load(open(f))
    vp = d['via_plan']
    br = vp['bundle_report']
    bus = set()
    for b in br['list']:
        bus |= set(b['nets'])
    c = {}
    for o in d['list']:
        k = o['class'] + ('/bus' if o['net'] in bus else '/non')
        c[k] = c.get(k, 0) + 1
    r = dict(board=d['board'].split('__')[-1][:22], opens=d['opens'], bus_nets=len(bus), counts=c,
             bus_vw=c.get('via/bus', 0) + c.get('wires/bus', 0), ours_mm=br.get('ours_mm'),
             ours_vias=br.get('ours_vias'), rows=br.get('ours_vias_grouped'),
             keys=[k for k in br if k != 'list'], bundle_one_layer=vp.get('bundle_one_layer'),
             vias=vp.get('vias'), designer_vias=d.get('designer', {}) if False else None)
    rows.append(r)
rows.sort(key=lambda r: -r['bus_vw'])
json.dump(rows, open('runs/builder/e314/table.json', 'w'), indent=1)
for r in rows:
    print(r['board'], r['opens'], r['bus_nets'], r['bus_vw'], r['counts'], r['ours_mm'], r['ours_vias'], r['rows'])
print(rows[0]['keys'])
