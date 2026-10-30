import json,os
p=os.environ['TMPDIR']+'/stages.json'
d=json.load(open(p))
for s in d:
    if s['id']=='rules':
        s['params']['neck_walled']=True
json.dump(d,open(p,'w'))
