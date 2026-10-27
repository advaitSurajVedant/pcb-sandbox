import subprocess,json,collections,re,sys
B='runs/e143/e148/pcbench__kitspace_PSLab/e148_arms/'
for tag,p in [('v40_input','v40/input'),('v40_routed','v40/routed'),('plan_input','plan15/input')]:
    o=f'runs/builder/e151/d_{tag}.json'
    subprocess.run(['tools/kicad-cli','pcb','drc','--format','json','--severity-error','-o',o,B+p+'.kicad_pcb'],capture_output=True)
    print(tag,dict(collections.Counter(x['type'] for x in json.load(open(o))['violations'])))
v=json.load(open('runs/builder/e151/psl/01-import.json'))['violations']
c=collections.Counter()
for x in v:
    if x['type']!='clearance':continue
    k=tuple(sorted(re.match(r'(\w+)',i['description']).group(1) for i in x['items']))
    c[(re.search(r'\(([^)]*)\)',x['description']).group(1),k)]+=1
print(c.most_common(8)); print(v[0]['description'],[i['description'] for i in v[0]['items']])
