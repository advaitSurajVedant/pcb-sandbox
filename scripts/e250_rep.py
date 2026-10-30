import json,sys
r=json.load(open(sys.argv[1]))
for x in r: print(x.get('bus'),x['n'],x.get('why','')[:70],x.get('order_ok'),x.get('attempts'))
