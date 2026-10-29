"""E212: per-wire rows over all split boards, then rows.jsonl + summary.json. usage: e212_all.py run [workers] [deadline_s] | agg"""
import json, subprocess, sys, time, math, random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sp = json.load(open("runs/builder/e076/splits.json"))
names = sp["train"] + sp["val"] + sp["test"]
names = [n for n in names if Path("runs/fixtures/%s/raw.kicad_pcb" % n).exists()]
out = Path("runs/builder/e212"); (out / "rows").mkdir(parents=True, exist_ok=True)
(out / "fail").mkdir(exist_ok=True)

def run(n):
    if (out / "rows" / (n + ".json")).exists() or (out / "fail" / n).exists() or time.time() > T_END:
        return
    try:
        p = subprocess.run(["uv", "run", "python", "scripts/e212_one.py", n], capture_output=True, timeout=200, text=True)
        if p.returncode:
            (out / "fail" / n).write_text(p.stderr[-300:])
    except Exception as e:
        (out / "fail" / n).write_text("timeout")

def auc(y, s):
    pos = [a for a, b in zip(s, y) if b]; neg = [a for a, b in zip(s, y) if not b]
    if not pos or not neg:
        return None
    w = 0.0
    for p in pos:
        for q in neg:
            w += 1.0 if p > q else 0.5 if p == q else 0.0
    return round(w / (len(pos) * len(neg)), 3)

def agg():
    author = sp["author_of"]
    rows = []
    for n in names:
        f = out / "rows" / (n + ".json")
        if f.exists():
            for r in json.load(open(f)):
                r["author"] = author.get(n, n)
                rows.append(r)
    auths = sorted({r["author"] for r in rows})
    random.Random(0).shuffle(auths)
    held = set(auths[:max(1, len(auths) // 5)])
    for r in rows:
        r["split"] = "held-out" if r["author"] in held else "train"
    with open(out / "rows.jsonl", "w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")
    tr = [r for r in rows if r["split"] == "train" and r["share"] is not None]
    ho = [r for r in rows if r["split"] == "held-out" and r["share"] is not None]
    def mean(x): return sum(x) / len(x) if x else None
    def key(r): return r["order"] + ("+2row" if r["two_row"] else "")
    m = {}
    for r in tr:
        m.setdefault(key(r), []).append(r["share"])
    gm = mean([r["share"] for r in tr])
    mm = {k: mean(v) for k, v in m.items()}
    def mae(f): return round(mean([abs(f(r) - r["share"]) for r in ho]), 3) if ho else None
    bykind = {}
    for r in rows:
        if r["share"] is not None:
            bykind.setdefault(key(r), []).append(r["share"])
    reasons = {}
    for r in rows:
        if r["changes_layer"]:
            reasons[r["why"]] = reasons.get(r["why"], 0) + 1
    bundles = {(r["board"], r["bundle"]) for r in rows}
    sub = lambda f: [r for r in ho if f(r)]
    res = {"rows": len(rows), "train": len([r for r in rows if r["split"] == "train"]), "held_out": len([r for r in rows if r["split"] == "held-out"]),
           "boards_tried": len(names), "boards_with_rows": len({r["board"] for r in rows}), "bundles": len(bundles),
           "held_out_authors": len(held), "authors": len(auths),
           "share_by_order_kind": {k: {"n": len(v), "mean": round(mean(v), 3), "kept50": round(sum(1 for s in v if s >= .5) / len(v), 3)} for k, v in bykind.items()},
           "layer_change_rate": round(mean([r["changes_layer"] for r in rows]), 3) if rows else None,
           "via_in_row_rate_of_changers": round(mean([r["via_in_row"] for r in rows if r["changes_layer"]]), 3) if reasons else None,
           "layer_change_reasons": reasons,
           "baseline_keep_all_pred1": {"heldout_MAE_share": mae(lambda r: 1.0),
                                       "AUC_layer_change": 0.5},
           "baseline_order_kind_rule": {"heldout_MAE_share": mae(lambda r: mm.get(key(r), gm)),
                                        "AUC_layer_change": auc([r["changes_layer"] for r in ho], [mean([x["changes_layer"] for x in tr if key(x) == key(r)] or [0.5]) for r in ho])},
           "train_mean_changes_layer_by_kind": {k: round(mean([x["changes_layer"] for x in tr if key(x) == k]), 3) for k in mm},
           "heldout_two_row_n": len(sub(lambda r: r["two_row"])), "heldout_mixed_n": len(sub(lambda r: r["order"] == "mixed")),
           "failed_boards": len(list((out / "fail").iterdir()))}
    (out / "summary.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res)[:1500])

if sys.argv[1] == "run":
    T_END = time.time() + float(sys.argv[3] if len(sys.argv) > 3 else 500)
    with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 8) as ex:
        list(ex.map(run, names))
    print("done rows", len(list((out / "rows").iterdir())), "fail", len(list((out / "fail").iterdir())), "of", len(names))
else:
    agg()
