import json, os
R = 'runs/autopsy/fr-keepout@v63-e14-c2/dev-v2-rs2/'
print(sorted(os.listdir(R))[:6])
d = json.load(open(R + 'pcbench__karabas-nano_karabas-nano-revB.json'))
for k, v in d.items():
    if k != 'list':
        print(k, str(v)[:200])
print(json.dumps(d['list'][0])[:400])
for f in ["1efb10c525127ea8", "c82febb9497cd46e"]:
    t = json.load(open("data/trunks/%s.json" % f))
    print(t['board_key'], t['board'])
