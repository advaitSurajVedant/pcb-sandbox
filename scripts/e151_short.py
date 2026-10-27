import json,re,sys
v=[x for x in json.load(open(sys.argv[1]))['violations'] if x['type']=='clearance']
s=[]
for x in v:
    m=re.search(r'clearance ([\d.]+) mm; actual ([\d.]+)',x['description']); s.append(float(m.group(1))-float(m.group(2)))
s.sort(); n=len(s)
print(n,'short<0.01:',sum(a<.01 for a in s),'<0.03:',sum(a<.03 for a in s),'max',round(s[-1],3),'median',round(s[n//2],4))
