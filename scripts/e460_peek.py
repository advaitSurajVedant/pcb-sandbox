import json, collections
d = json.load(open('runs/builder/e375/full/aleste/lay.json'))
g = d['groups']
print(len(g), list(g[0]))
print(json.dumps({k: v for k, v in g[0].items() if k != 'uw_nets'})[:700])
print(collections.Counter(str(x.get('why')) for x in d['timing']['groups']))
print(collections.Counter(str(x.get('why')) for x in g))
