import json, glob
n = 0
skip = ('net', 'a', 'b', 'class', 'width', 'length', 'power', 'blockers')
for f in sorted(glob.glob('runs/autopsy/fr-keepout@v40-e14-c2/*/*.json')):
    d = json.load(open(f))
    if not isinstance(d.get('list'), list):
        continue
    for o in d['list']:
        if o['class'] == 'walled':
            n += 1
            extra = dict((k, v) for k, v in o.items() if k not in skip)
            print(d['board'][8:30], o['net'], o['a'], o['b'], o['width'], o['length'], extra, o['blockers'])
print(n)
