import json, collections
d = json.load(open('runs/builder/e472/dbg_clash.json'))
grp = {}
for nm in ('/A0', '/A1', '/A2', '/A3', '/A4', '/A5'): grp[nm] = 'U1U2-6'
for nm in ('/KB4',): grp[nm] = 'J5RN5'
for nm in ('/KB5', '/KB6', '/KB7'): grp[nm] = 'KB'
for nm in ('/SPECIAL', '/MAGIC', '/TURBO'): grp[nm] = 'J5U6'
for nm in ('/D3', '/D4', '/D5', '/D6'): grp[nm] = 'D'
c = collections.Counter(); loc = collections.defaultdict(list)
for x in d:
    k = (grp.get(x['qi'][0]), grp.get(x['qj'][0]), x['qi'][1], x['qj'][1])
    c[k] += 1; loc[k].append((x['qi'][2], x['qi'][3]))
for k, v in c.most_common(10): print(k, v, loc[k][:3])
