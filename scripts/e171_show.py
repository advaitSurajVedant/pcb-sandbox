import json
d = json.load(open('lab/experiments/E082.json'))
for k in ('verdict', 'result', 'lesson'):
    print(k, ':', d[k][:1800])
