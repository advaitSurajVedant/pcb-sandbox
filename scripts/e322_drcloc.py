import json,sys,collections
d=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
def key(v): return (v['type'],tuple(sorted(i['description'][:40] for i in v['items'])))
base=collections.Counter(key(v) for v in d.get('violations',[]) ) if False else None
bk=collections.Counter(v['type'] for v in b['violations'])
out=[]
for v in d['violations']:
    if v['type'] in('shorting_items','clearance','hole_clearance','tracks_crossing'):
        out.append((v['type'],[ (i['description'][:60],round(i['pos']['x'],3),round(i['pos']['y'],3)) for i in v['items']]))
for o in out[:int(sys.argv[3])]: print(o)
