import sys
sys.argv=['x']
src=open('scripts/e443_designer.py').read().split('rows = []')[0]
exec(src)
for n in ['/~{INT}','/~{IORQ}']:
    print(n, n in des['nets'], sum(1 for t in DT if t[3]==n), sum(1 for v in DV if v[1]==n), [ (p[0],p[1],p[6]) for p in des['pads'] if des['nets'][p[7]]==n])
    print([ (t[0],t[1],t[2]) for t in DT if t[3]==n][:6])
print([x['a'] for x in d['list'] if x['net']=='/~{INT}'],[x['b'] for x in d['list'] if x['net']=='/~{INT}'])
