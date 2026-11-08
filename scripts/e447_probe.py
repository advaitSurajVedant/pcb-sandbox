import json
for k in ('1efb10c525127ea8', 'c82febb9497cd46e'):
    d = json.load(open('data/trunks/%s.json' % k))
    print(k, d['segments'][0], str(d['stats'])[:200])
