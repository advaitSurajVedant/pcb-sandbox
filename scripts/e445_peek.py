import json
for p in ['1efb10c525127ea8', 'c82febb9497cd46e']:
    d = json.load(open('data/trunks/%s.json' % p))
    print(p, list(d), len(d['segments']), d['segments'][0], len(set(s['net'] for s in d['segments'])))
    print(dict((k, str(v)[:150]) for k, v in d.items() if k != 'segments'))
