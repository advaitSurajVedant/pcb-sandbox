p='router/fr_keepout/chain_trunk.py'
L=open(p).read().split('\n')
a=next(i for i,l in enumerate(L) if l=='        res = {}')
b=next(i for i,l in enumerate(L) if l.startswith('        for k_ in res:'))
new=open('scripts/e322_newblock.py').read().rstrip('\n').split('\n')
L=L[:a]+new+L[b+3:]
s='\n'.join(L).replace("LASTDUMP = {}\n","LASTDUMP = {}\nPERWIRE = os.environ.get('PERWIRE') == '1'   # E322 s2: each pin picks its layer inside the negotiation\n",1)
open(p,'w').write(s)
