import json
rows=[json.loads(l) for f in ['runs/builder/e506/c1/rows.jsonl','runs/builder/e508/rows.jsonl'] for l in open(f)]
out=["| board | arm | seed | opens | f/v/w/wall | fr1_unrouted | fr1_wall | drc | shorts | vias | load_end |","|--|--|--|--|--|--|--|--|--|--|--|"]
for r in sorted(rows,key=lambda r:(r['board'],r['arm'],r.get('seed',0))):
    c=r['classes'];out.append(f"| {r['board'][:12]} | {r['arm']} | {r.get('seed',0)} | {r['opens']} | {c['free']}/{c['via']}/{c['wires']}/{c['walled']} | {r.get('fr1_unrouted','')} | {r.get('fr1_wall_s','')} | {r['drc_errors']} | {r['drc_shorts']} | {r['vias']} | {max(r['load_end']):.0f} |")
open('runs/builder/e508/table.md','w').write("\n".join(out)+"\n")
