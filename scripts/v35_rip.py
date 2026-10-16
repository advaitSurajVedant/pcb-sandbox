import json,glob,re
for f in sorted(glob.glob('runs/builder/fr-keepout-v35/fixed/on/*/r*/log.txt')):
    t=open(f).read()
    m=re.search(r'"fr_ripup":\s*(\{.*?\]\s*\}|\{[^{}]*\})',t)
    print(f.split('/')[-3][9:25],f.split('/')[-2],(m.group(1)[:230] if m else 'NO fr_ripup'))
