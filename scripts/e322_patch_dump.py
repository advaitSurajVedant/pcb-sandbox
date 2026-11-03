import re
p='router/fr_keepout/chain_trunk.py'
s=open(p).read()
s=s.replace("""                nconf = int(sum(c.sum() for c in confl.values()))
""","""                nconf = int(sum(c.sum() for c in confl.values()))
                if os.environ.get('DUMP'):
                    LASTDUMP[(ck, lname)] = (ps, {n_: np.argwhere(c) for n_, c in confl.items() if c.any()},
                                             {n_: [np.argwhere(infl[m_]) for m_ in [n_]][0] for n_ in nets_ord if False}, (wx0, wy0, G))
""")
s=s.replace("T0 = time.time()\n","T0 = time.time()\nLASTDUMP = {}\n",1)
open(p,'w').write(s)
