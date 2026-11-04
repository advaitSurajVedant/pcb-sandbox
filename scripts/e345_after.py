"""E345: what-if means from runs/builder/e345/rows.jsonl, and the srambo_1 over-length nets."""
import json, sys, math
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
rows = [json.loads(l) for l in open(ROOT / "runs/builder/e345/rows.jsonl")]
R = [r for r in rows if r["net_des"]]
n = len(R)
base = sum(r["cov"] for r in R) / n
print("boards with designer copper", n, "mean cov", round(base, 3), "(all 34 incl 2 empty:", round(sum(r["cov"] or 0 for r in rows) / len(rows), 3), ")")
bad = max(abs(r["net_ours"] - (r["net_des"] - sum(v for k, v in r["net"].items() if k != "over") + r["net"]["over"])) / max(r["net_des"], 1) for r in R)
print("net-length sum check, worst board rel err", round(bad, 4))
bad2 = max(r["sum_err"] for r in rows)
print("side-by-side sum check worst", bad2)
for k in ("a", "f", "c", "e", "g", "d"):
    m = sum(min((r["net_ours"] + r["net"][k] - r["net"]["over"] * 0) / r["net_des"], 9) for r in R) / n
    print("remove", k, "alone: mean cov", round(m, 3))
m = sum((r["net_ours"] + r["net"]["a"] + r["net"]["f"]) / r["net_des"] for r in R) / n
print("remove a+f", round(m, 3))
from router import e338_lay_search as m_
a = m_.e5.ap()
n_ = "srambo_1_srambo_1"
wd = ROOT / "runs/builder/e343/work" / n_ / "R"
des = a._designer(ROOT, "pcbench__" + n_) or a._designer(ROOT, n_)
ob = a._segs_by_net(a.parse_board(wd / "lay.kicad_pcb"))
db = a._segs_by_net(a.parse_board(des))
L = lambda ss: sum(math.hypot(q[2] - q[0], q[3] - q[1]) for q in ss)
big = sorted(((L(ob[k]) - L(db.get(k, [])), k, round(L(ob[k]), 1), round(L(db.get(k, [])), 1), len(ob[k])) for k in ob), reverse=True)[:6]
print("srambo nets ours-designer:", big)
print("srambo nets with ours but no designer copper:", sum(1 for k in ob if k not in db), "of", len(ob))
