import re,sys,json,collections
f="runs/builder/pv2-4c-preview/avr_frs_shield_avr_frs/"
t=open(f+"routed.kicad_pcb").read()
m=re.search(r'\(net (\d+) "/4"\)',t); nid=m.group(1)
c=collections.Counter()
for s in re.finditer(r'\(segment\s.*?\(width ([\d.]+)\).*?\(net (\d+)\)',t,re.S):
    if s.group(2)==nid and '(segment' not in s.group(0)[9:]: c[s.group(1)]+=1
print("net /4 id",nid,dict(c),"limit",json.load(open(f+"limits_used.json"))["/4"])
