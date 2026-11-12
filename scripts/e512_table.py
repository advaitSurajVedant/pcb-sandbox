import json
rows=[r for r in json.load(open('runs/builder/e512/rows.json')) if r['budget']]
o=["# E512 step 1: Freerouting leftover time, v63 dev runs (informational)","",
"left_after_FR = budget - cap (the FR share); left_end = budget - runtime_s (after all stages). Source: candidate.log + autopsy json of fr-keepout@v63-e14-c1..c3. Seed = run c1..c3. Stop reason is not logged as such; total_s < cap means FR ended before its share.","",
"| board | seed | budget s | FR cap s | total_s | runtime s | left_end s | opens | free |","|---|---|---|---|---|---|---|---|---|"]
tot={}
for r in rows:
    le=r['budget']-r['runtime']
    o.append(f"| {r['board'][:24]} | {r['seed']} | {r['budget']:.0f} | {r['cap']:.0f} | {r['total']:.0f} | {r['runtime']:.0f} | {le:.0f} | {r['opens']} | {r['free']} |")
    tot.setdefault(r['seed'],[0,0]); tot[r['seed']][0]+=r['free']
    if le>=60: tot[r['seed']][1]+=r['free']
o+=["","free opens total / on boards with >=60 s left at end, per seed: "+json.dumps(tot)]
open('runs/builder/e512/leftover.md','w').write("\n".join(o)+"\n")
print("\n".join(o[-1:]))
