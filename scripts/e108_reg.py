import json,subprocess
s=json.loads(subprocess.check_output(['python3','tools/lab.py','version','stages','fr-keepout-v40']))
for x in s:
    if x['id']=='freerouting': x['params']['clock']='max(v40 clock, budget - elapsed - reserve) (E105)'
    if x['id']=='reroute':
        x['params']['skip_above_budget_s']=600
        x['does']+=' Skipped on boards with budget above 600 s (it connects nothing there); its time goes to Freerouting.'
json.dump(s,open('runs/builder/e108/stages52.json','w'))
