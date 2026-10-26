import sys, collections, json
sys.path.insert(0, "scripts")
import e142_plan as P
A = P.A
plan, _ = P.plan_nets(sys.argv[1])
b = A.parse_board(sys.argv[2])
nets, lay = b["nets"], b["layers"]
c = collections.defaultdict(collections.Counter)
for t in b["tracks"]:
    n = nets[t[6]]
    if n in plan:
        c[plan[n]][lay[t[5]]] += 1
print(json.dumps({k: dict(v) for k, v in c.items()}))
