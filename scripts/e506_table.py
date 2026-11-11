import json
rows=[json.loads(l) for l in open('runs/builder/e506/c1/rows.jsonl')]
out=["| board | arm | opens | free/via/wires/walled | drc | shorts | vias |","|--|--|--|--|--|--|--|"]
for r in sorted(rows,key=lambda r:(r['board'],r['arm'])):
    c=r['classes'];out.append(f"| {r['board'][:12]} | {r['arm']} | {r['opens']} | {c['free']}/{c['via']}/{c['wires']}/{c['walled']} | {r['drc_errors']} | {r['drc_shorts']} | {r['vias']} |")
print("\n".join(out))
