import json
s = json.load(open('runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/summary.json'))
r = s['rows'][0]
print(list(r))
for k, v in r.items():
    if not isinstance(v, (dict, list)):
        print(k, v)
print(list(s['aggregate'])[:20])
