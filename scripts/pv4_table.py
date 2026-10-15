"""Class table for placement-v4's three re-scored runs (rows from pv4_rescore.py). Prints <= 20 lines."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

D = Path(sys.argv[1] if len(sys.argv) > 1 else "runs/builder/placement-v10/step1")


def band(p):
    return "small" if p <= 120 else "medium" if p <= 250 else "large"


def per_run(r):
    t = r["tiers"] or {}
    d = t.get("detail") or {}
    req = d.get("required")
    unconn = d.get("unconnected_legal")
    errs = {k: v for k, v in (d.get("error_types") or {}).items() if v}
    return {"P0": bool(r["P0_ok"]), "open": unconn, "errs": errs, "n_err": t.get("T3_drc_errors"),
            "T1": t.get("T1_shorts"), "clean": bool(r["P0_ok"] and t.get("clean_pass")), "req": req,
            "T2": t.get("T2_legal_completion")}


rows = defaultdict(dict)
for ln in (D / "rows.jsonl").read_text().splitlines():
    if ln.strip():
        r = json.loads(ln)
        rows[r["board"]][r["run"]] = (r, per_run(r))


def pads(bid):
    for r, _ in rows[bid].values():
        c = (r.get("p0") or {})
        if c.get("free") is not None:
            return None
    return None


def padcount(bid):
    p = D / "_boards" / bid / "input.kicad_pcb"
    return len(p.read_text().split("(pad ")) - 1 if p.is_file() else 0


out = {}
for bid, runs in sorted(rows.items()):
    ps = [x for _, x in runs.values()]
    n = len(ps)
    if all(x["clean"] for x in ps):
        cls = "CLEAN-3"
    elif sum(not x["P0"] for x in ps) >= 2:
        cls = "P0"
    else:
        bad = [x for x in ps if not x["clean"] and x["P0"]]
        only_open = [x for x in bad if (x["open"] or 0) > 0 and not x["n_err"]]
        if len(only_open) >= 2:
            cls = "OPEN-ONLY"
        else:
            e = [x for x in bad if not (x["open"] or 0) and x["errs"] and len(x["errs"]) == 1]
            ty = Counter(next(iter(x["errs"])) for x in e)
            cls = f"ERR-ONLY:{ty.most_common(1)[0][0]}" if len(e) >= 2 and ty.most_common(1)[0][1] >= 2 else "MIXED"
    best_open = min((x["open"] if x["open"] is not None else 10**6) for x in ps)
    best_err = min((x["n_err"] if x["n_err"] is not None else 10**6) for x in ps)
    out[bid] = {"class": cls, "pads": padcount(bid), "band": band(padcount(bid)), "runs": len(ps),
                "best_open": best_open, "best_err": best_err,
                "per_run": {k: v[1] for k, v in runs.items()}}
cnt = defaultdict(Counter)
for b, o in out.items():
    cnt[o["class"]][o["band"]] += 1
nc = {c: sum(v.values()) for c, v in cnt.items() if c != "CLEAN-3"}
clus = max(nc, key=lambda c: (nc[c], cnt[c]["small"])) if nc else None


def is_target(o):
    if o["class"] != clus:
        return False
    return o["best_open"] <= 3 if clus == "OPEN-ONLY" else o["best_err"] <= 3 if clus.startswith("ERR") else False


targets = sorted(b for b, o in out.items() if is_target(o))
clean = sorted((b for b, o in out.items() if o["class"] == "CLEAN-3"), key=lambda b: out[b]["pads"])[:5]
(D / "table.json").write_text(json.dumps({"boards": out, "counts": {c: dict(v) for c, v in cnt.items()},
                                          "cluster": clus, "targets": targets, "clean_set": clean}, indent=1))
print("boards", len(out), "rows", sum(o["runs"] for o in out.values()))
for c, v in sorted(cnt.items()):
    print(f"{c:28s} small {v['small']:2d} medium {v['medium']:2d} large {v['large']:2d}")
print("cluster:", clus)
print("targets:", targets)
print("clean set:", clean)
