import json
t=json.load(open('runs/builder/e241DE/trace.json'))
for i,(s,l) in enumerate(zip(t['sequence'],t['alone'])):
    print(i,s['net'],s['bundle'],'alone',l['laid'],'seq',s['laid'],str(s['fails'])[:150],s['designer_block'])
