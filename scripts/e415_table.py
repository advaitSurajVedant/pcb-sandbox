import json
O='runs/builder/e415/'
out=['# E415 s1: bundle side-by-side, v63 c3 vs v65 test (informational)\n']
for b in ['Aleste-520EX_aleste','karabas-nano_karabas-nano-revB']:
    a=json.load(open(O+b+'.v63.json')); c=json.load(open(O+b+'.v65.json'))
    rows=[]
    for x,y in zip(a['list'],c['list']):
        assert x['nets']==y['nets']
        d=x['designer_mm']; k3=min(x['ours_mm'],d); k5=min(y['ours_mm'],d)
        rows.append((k3-k5,x['a'],x['b'],x['wires'],d,k3,k5))
    out.append(f"\n## {b}\nv63: kept {a['kept_mm']} / designer {a['designer_mm']} = score {a['score']}; v65: kept {c['kept_mm']} = score {c['score']}; change {round(c['kept_mm']-a['kept_mm'],1)} mm ({round(100*(c['kept_mm']-a['kept_mm'])/a['kept_mm'],1)}%); vias v63 {a['ours_vias']} (rows {a['ours_vias_grouped']}), v65 {c['ours_vias']} (rows {c['ours_vias_grouped']})\n")
    out.append('Biggest losses (top 8) and gains (top 3), kept mm = min(ours, designer):\n\n| bundle | wires | designer | v63 kept | v65 kept | change |\n|---|---|---|---|---|---|')
    rows.sort(reverse=True)
    for r in rows[:8]+rows[-3:]:
        out.append(f"| {r[1]}->{r[2]} | {r[3]} | {r[4]} | {r[5]} | {r[6]} | {round(r[6]-r[5],1)} |")
    out.append(f"\nbundles worse {sum(1 for r in rows if r[0]>0.05)}, better {sum(1 for r in rows if r[0]<-0.05)} of {len(rows)}")
open(O+'../e415/s1.md','w').write('\n'.join(out)+'\n')
print('\n'.join(out)[:3500])
