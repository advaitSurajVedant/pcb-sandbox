p='router/core/spine.py'
s=open(p).read()
s=s.replace("""        for a, c in T.query_pairs(TIGHT):
            ga, ka, sa = meta[li][a]""","""        for a, c in T.query_pairs(TIGHT):
            if E248 and meta[li][a][0] == meta[li][c][0] and math.dist(pts[li][a], pts[li][c]) >= SAMETIGHT:
                continue
            ga, ka, sa = meta[li][a]""",1)
s=s.replace("""LEGAL_LOG = []
""","""LEGAL_LOG = []
SAMETIGHT = float(os.environ.get("E248_SAME", "0.1"))   # E248: lanes of one bus closer than this (centre to centre) overlap
""",1)
open(p,'w').write(s)
