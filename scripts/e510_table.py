import json, glob, re, statistics as st, collections

S = dict(Aleste=set("/CPU/D%d" % i for i in range(8)), karabas=set(["/KB0", "/KB1", "/KB2", "/KB3"]),
         PSLab=set(["CS.E2", "CS.E1", "SDI", "SCK", "SDO"]))
rows = {}
for l in open('runs/builder/e510/c1/rows.jsonl'):
    r = json.loads(l)
    rows[(r['board'], r['arm'], r['seed'])] = r
T = collections.defaultdict(list)
for d in sorted(glob.glob('runs/builder/e510/c1/work/*/b.json')):
    arm, s, b = re.match(r".*/(\w+)-s(\d)-(.*)/b.json", d).groups()
    s = int(s)
    k = [x for x in S if x.lower() in b.lower()][0]
    j = json.load(open(d))
    sel = [x for x in j['list'] if set(x['nets']) & S[k]]
    mm = sum(x['ours_mm'] for x in sel)
    r = [v for kk, v in rows.items() if kk[1] == arm and kk[2] == s and k.lower() in kk[0].lower()][0]
    T[(k, arm)].append((s, r['opens'], round(mm, 1), j['ours_mm'], r['vias'], len(sel), r['classes']))
out = []
for (k, arm), v in sorted(T.items()):
    v.sort()
    out.append("%s %s opens %s | spec-bundle mm %s (mean %.1f; bundles hit %s) | all-bundle mm %s | vias %s | causes s0 %s" % (
        k, arm, [x[1] for x in v], [x[2] for x in v], st.mean(x[2] for x in v), v[0][5], [x[3] for x in v], [x[4] for x in v], v[0][6]))
open('runs/builder/e510/table.md', 'w').write("\n".join(out) + "\n")
print("\n".join(o[:260] for o in out))
