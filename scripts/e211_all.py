"""E211: bundles vs designer over the train/val/test split boards (never eval). usage: e211_all.py [max_boards] [workers]"""
import json, subprocess, sys, math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sp = json.load(open("runs/builder/e076/splits.json"))
names = sp["train"] + sp["val"] + sp["test"]
names = [n for n in names if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists()]
names = names[::max(1, len(names) // int(sys.argv[1]))] if len(sys.argv) > 1 else names
out = Path("runs/builder/e211"); out.mkdir(parents=True, exist_ok=True)

def run(n):
    f = out / (n + ".json")
    if not f.exists():
        try:
            subprocess.run(["uv", "run", "python", "scripts/e211_one.py", n], capture_output=True, timeout=240)
        except Exception:
            pass
    return n, f.exists()

with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 6) as ex:
    res = list(ex.map(run, names))

def cen(p):
    return (sum(x for x, y in p) / len(p), sum(y for x, y in p) / len(p))

rows = []
nb = 0
for n, ok in res:
    if not ok:
        continue
    r = json.load(open(out / (n + ".json")))
    pins = 0
    for b in r["list"]:
        a, c = cen(b["ends_a"]), cen(b["ends_b"])
        d = math.dist(a, c)
        ref = max(b["wires"] - 1, 1) * d
        share = min(1.0, b["designer_mm"] / ref) if ref > 0 else 0
        rows.append({"board": n, "wires": b["wires"], "order": b["order"], "nconn": r["wires"], "share": share,
                     "vias": b["designer_vias"], "grouped": b["designer_vias_grouped"], "dist": d,
                     "rows2": len({round(x, 1) for x, y in b["ends_a"]}) > 1 and len({round(y, 1) for x, y in b["ends_a"]}) > 1})
json.dump(rows, open(out / "summary_rows.json", "w"))
print("boards run", len(names), "ok", sum(1 for n, o in res if o), "with bundles", len({r["board"] for r in rows}), "bundles", len(rows))
def pct(x, den):
    return round(100 * x / den) if den else None
def stat(label, rs):
    if not rs:
        return
    k = sum(1 for r in rs if r["share"] >= 0.5)
    nv = sum(1 for r in rs if r["vias"] > 0)
    g = sum(r["grouped"] for r in rs); v = sum(r["vias"] for r in rs)
    print(label, "n", len(rs), "kept>=50%:", pct(k, len(rs)), "% median share", round(sorted(r["share"] for r in rs)[len(rs) // 2], 2),
          "| with vias", pct(nv, len(rs)), "% | vias/bundle", round(v / len(rs), 1), "grouped share", pct(g, v), "%")
stat("all", rows)
for lo, hi in ((0, 3), (3, 6), (6, 1000)):
    stat("wires %d-%d" % (lo, hi - 1), [r for r in rows if lo <= r["wires"] < hi])
for o in sorted({r["order"] for r in rows}):
    stat("order " + o, [r for r in rows if r["order"] == o])
stat("two-row end", [r for r in rows if r["rows2"]])
