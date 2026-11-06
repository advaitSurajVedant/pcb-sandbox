import json,glob
ok=0;L=[]
for p in sorted(glob.glob('runs/builder/e391s2/ident/*_w*.json')):
    r=json.load(open(p))[0]; s=r.get('start'); ok+= isinstance(s,int) and 0<=s<=2; L.append('%s:%s'%(p.split('/')[-1][:-5],s))
print(' '.join(L)); print('ok',ok)
