import json
P=json.load(open('runs/builder/grouping-model/step3/part1.json'))
rows={}
for r in P: rows.setdefault(r['board'],{})[r['run']]=r
bad=[b for b,v in rows.items() if not all(x['clean'] for x in v.values())]
out=['# pcb-foii PART 1 (informational): large dev-v2 boards not clean in every v34 e9 run','',
'| board | pads | run | fr exit | fr cap s | fr unrouted | final opens | total s |','|---|---|---|---|---|---|---|---|']
nk=0;n=0
for b in sorted(bad):
  for run in (1,2,3):
    r=rows[b][run]
    L=open(f'runs/eval/fr-keepout@v34-e9-r{run}/dev-v2-rs/pcbench__{b}/s0/candidate.log').readline()
    d=json.loads(L)
    ex=d.get('freerouting_exit');n+=1;nk+=ex!='ok'
    out.append(f"| {b} | {r['pads']} | {run} | {ex} | {d.get('freerouting_cap_s')} | {(d.get('fr_final') or {}).get('unrouted', r['fr_unrouted'])} | {r['opens']} | {d['total_s']} |")
out+=['',f'{len(bad)} boards; Freerouting exit not ok in {nk} of {n} runs.']
open('runs/builder/grouping-model/step4/part1.md','w').write('\n'.join(out)+'\n')
print(len(bad),nk,n)
