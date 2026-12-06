import json,glob,re,os
res=[]
for rj in open('runs/e575/out/rows.jsonl'):
    r=json.loads(rj)
    if r['arm']!='B' or r['opens']==0: continue
    d='runs/e575/out/'+r['job']+'/'
    fs=glob.glob(d+'*.kicad_pcb')
    if not fs: continue
    t=open(fs[0]).read()
    nl=len(re.findall(r'\(\d+ "[FB\w.]*\.Cu" signal',t)) or len(re.findall(r'\(\d+ "In\d+\.Cu" signal',t))+2
    used=set(re.findall(r'\((?:segment|via)\b.*?\(layer "?([\w.]+\.Cu)"?\)',t,re.S))
    v=len(re.findall(r'\n\s*\(via\b',t))
    cu=set(re.findall(r'\n\s*\(segment[^\n]*\n?[^\n]*?\(layer "([\w.]+\.Cu)"',t))
    res.append((r['board'],r['opens'],v,sorted(cu)))
print(len(res))
for x in res:
    if x[2]==0 or len(x[3])<2: print(x)
