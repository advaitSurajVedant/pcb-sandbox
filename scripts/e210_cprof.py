"""cProfile of router.core.plan.plan_board on one board: python scripts/e210_cprof.py <input.kicad_pcb>"""
import cProfile, pstats, sys, os, tempfile, json, time
sys.path.insert(0, ".")
from router.core import plan
inp = sys.argv[1]
od = tempfile.mkdtemp(dir=os.environ.get("TMPDIR", "."))
pr = cProfile.Profile()
t = time.time()
pr.enable()
plan.plan_board(inp, od, png=False)
pr.disable()
tot = time.time() - t
ps = pstats.Stats(pr)
rows = sorted(ps.stats.items(), key=lambda kv: -kv[1][3])[:12]
res = {"board": inp, "total_s": round(tot, 1),
       "top_cum": [(f"{k[0].split('/')[-1]}:{k[2]}", round(v[3], 1), v[1]) for k, v in rows]}
rows = sorted(ps.stats.items(), key=lambda kv: -kv[1][2])[:8]
res["top_self"] = [(f"{k[0].split('/')[-1]}:{k[2]}", round(v[2], 1), v[1]) for k, v in rows]
os.makedirs("runs/builder/e210", exist_ok=True)
json.dump(res, open("runs/builder/e210/cprof_" + os.path.basename(inp) + ".json", "w"), indent=1)
print(json.dumps(res)[:1800])
