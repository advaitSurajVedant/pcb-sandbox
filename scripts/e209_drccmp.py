import json, collections, sys
a = json.load(open(sys.argv[1]))
b = json.load(open(sys.argv[2]))
def cnt(d):
    return collections.Counter(v['type'] for v in d.get('violations', []))
ca, cb = cnt(a), cnt(b)
print('out', dict(ca))
print('in ', dict(cb))
print('new', {k: ca[k] - cb.get(k, 0) for k in ca if ca[k] != cb.get(k, 0)})
