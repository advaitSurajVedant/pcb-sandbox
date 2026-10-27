import json, os, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, ".")
from router.fr_keepout import pick_fact as pf
cases = json.load(open("runs/builder/e155/cases.json"))
names = [c["id"].replace("pcbench__", "") for c in cases]


def f(n):
    p = os.path.expanduser("~/pcb-data/pcbench/" + n + "/unrouted.kicad_pcb")
    try:
        d = pf.facts(p)
    except Exception as e:
        return n, {"error": str(e)[:80]}
    d["pick"] = "plan" if d["area_per_conn"] <= pf.THRESHOLD and d["conn"] >= pf.MIN_CONN else "v40"
    return n, d


with ThreadPoolExecutor(8) as ex:
    out = dict(ex.map(f, names))
json.dump(out, open("runs/builder/e159/s1.json", "w"), indent=1)
for k, v in sorted(out.items(), key=lambda kv: kv[1].get("area_per_conn", 1e9)):
    if v.get("area_per_conn", 99) < 30:
        print(k[:36], v.get("conn"), round(v.get("area_per_conn", -1), 1), v.get("pick"))
print("errors", [k for k, v in out.items() if "error" in v], "plan", [k[:20] for k, v in out.items() if v.get("pick") == "plan"])
