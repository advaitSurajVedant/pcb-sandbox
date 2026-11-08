import json
d=json.load(open('runs/builder/e441/rows.json'))
print(type(d), len(d)); r=d[0] if isinstance(d,list) else list(d.items())[0]; print(str(r)[:600])
