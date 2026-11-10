"""E497 s4: per-link table from both arms' routed boards (informational)."""
import csv, json, pcbnew

rows = list(csv.DictReader(open('runs/builder/e497/s3_split.csv')))
out = {}
for arm in 'AB':
    b = pcbnew.LoadBoard('runs/builder/e497/' + arm + '/routed.kicad_pcb')
    lay = {}
    nv = {}
    for t in b.GetTracks():
        n = t.GetNetname()
        if t.GetClass() == 'PCB_VIA':
            nv[n] = nv.get(n, 0) + 1
        else:
            d = lay.setdefault(n, {})
            k = b.GetLayerName(t.GetLayer())
            d[k] = round(d.get(k, 0) + t.GetLength() / 1e6, 1)
    res = {}
    for r in rows:
        res[r['net']] = {'mm': lay.get(r['net'], {}), 'vias': nv.get(r['net'], 0)}
    res['_total_vias'] = sum(nv.values())
    out[arm] = res
json.dump(out, open('runs/builder/e497/s4_links.json', 'w'))
for r in rows:
    n = r['net']
    print(n[4:-7], r['layer'][:5], 'A', out['A'][n], 'B', out['B'][n])
print(out['A']['_total_vias'], out['B']['_total_vias'])
