import json, collections, sys
o = sys.argv[1]
a = collections.Counter(v['type'] for v in json.load(open(o + '/drc.json'))['violations'])
b = collections.Counter(v['type'] for v in json.load(open('runs/builder/e321/drc_base.json'))['violations'])
print(json.dumps({k: a[k] - b[k] for k in a if a[k] != b[k]}))
