"""pcb-spy (informational, static only, NO routing): static placement numbers vs routed loss on place-v1.
usage: taskset -c 8-15,24-31 uv run python scripts/static_vs_routed.py
 -> runs/builder/static-vs-routed/{table.tsv,summary.json,control.json}
Static columns come from scripts/placement_compare.py metrics() on the run's placed.kicad_pcb (area=bbox area of free
boxes [mm2], gap_med [mm], rudy_peak, rudy_p95, hpwl=wire length [mm]).  Ratio = value / same board's value on
data/boards/placement/<b>/reference.kicad_pcb ("human"; only 2 boards have a human run row).
Routed columns, from a run's rows.jsonl row (or board dir row.json):
 T2 = tiers.T2_legal_completion; lost = round((1-T2)*tiers.detail.required) (no lost-connection count in the row,
 so 1-T2 scaled); T1 = tiers.T1_shorts; T3 = tiers.T3_drc_errors; runtime_s = router.wall_s;
 cap = wall_s >= .95*inner_router.budget_s; unrouted = tiers.detail.unconnected_legal;
 deleted = tiers.detail.deleted_copper (as stored)."""
import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parent.parent
OUT = R / "runs/builder/static-vs-routed"
RUNS = ["human-place-v1-check2a", "grid-place-v1-check2b", "placement-v1-check2b", "placement-v2-place-v1-draft"]
STAT = ("area", "gap_med", "rudy_peak", "rudy_p95", "hpwl")


def auc(x, lab):
    """chance that a positive (lab True) has the higher value than a negative; ties count half."""
    x = np.asarray(x, float)
    lab = np.asarray(lab, bool)
    pos, neg = x[lab], x[~lab]
    if not len(pos) or not len(neg):
        return None
    return float(np.mean([(a > b) + 0.5 * (a == b) for a in pos for b in neg]))


def _rk(a):
    a = np.asarray(a, float)
    o = np.argsort(a, kind="stable")
    r = np.empty(len(a))
    i = 0
    while i < len(a):
        j = i
        while j + 1 < len(a) and a[o[j + 1]] == a[o[i]]:
            j += 1
        r[o[i:j + 1]] = (i + j) / 2.0
        i = j + 1
    return r


def spearman(x, y):
    if len(x) < 3:
        return None
    rx, ry = _rk(x), _rk(y)
    if rx.std() == 0 or ry.std() == 0:
        return None
    return float(np.corrcoef(rx, ry)[0, 1])


def sign_count(pairs):
    """pairs: (static_a, loss_a, static_b, loss_b). Over pairs whose loss differs (static ties dropped):
    k = pairs where the higher-static one loses more; n = pairs counted; two-sided exact binomial p at .5."""
    k = n = 0
    for sa, la, sb, lb in pairs:
        if la == lb or sa == sb:
            continue
        n += 1
        k += (sa > sb) == (la > lb)
    p = None
    if n:
        t = min(k, n - k)
        p = min(1.0, 2 * sum(math.comb(n, i) for i in range(t + 1)) / 2 ** n)
    return k, n, p


def load(run):
    d = R / "runs/eval" / run / "place-v1"
    rows = {}
    rp = d / "rows.jsonl"
    if rp.exists():
        for ln in open(rp):
            r = json.loads(ln)
            rows[r["board"]] = r
    for b in d.iterdir():
        if b.is_dir() and b.name not in rows and (b / "row.json").exists():
            r = json.load(open(b / "row.json"))
            r["board"] = b.name
            rows[b.name] = r
    return d, rows


def main():
    sys.argv = sys.argv[:1]
    sys.path.insert(0, str(R))
    from router.place import pcb_ops
    src = (R / "scripts/placement_compare.py").read_text().rstrip()
    assert src.endswith("\nmain()")
    ns = {"__file__": str(R / "scripts/placement_compare.py"), "__name__": "pc"}
    exec(compile(src[:-len("main()")], "placement_compare.py", "exec"), ns)  # its metrics(), without running its main()

    class pc:
        metrics = staticmethod(ns["metrics"])
        DATA = ns["DATA"]
    OUT.mkdir(parents=True, exist_ok=True)
    DATA = pc.DATA

    def stat(pcb, b):
        fixed = DATA / b / "fixed.json"
        d0 = pcb_ops.dump(str(DATA / b / "input.kicad_pcb"), str(fixed))
        pts = np.array([pt for ring in d0["area"] for pt in ring])
        ab = (pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max())
        return pc.metrics(pcb, fixed, ab)

    ref = {}
    table, missing, proc = [], [], {}
    for run in RUNS:
        d, rows = load(run)
        ir, src = {}, "none"
        if (d / "meta.json").exists():
            ir = json.load(open(d / "meta.json"))["key"].get("inner_router") or {}
            src = "meta.json key.inner_router"
        else:
            r0 = next(iter(rows.values()), {})
            ir = r0.get("inner_router") or {}
            src = "board row.json inner_router" if ir else "none"
        proc[run] = {"rows": len(rows), "commit": ir.get("commit", "unknown"), "budget_s": ir.get("budget_s", "unknown"),
                     "seed": ir.get("seed", "unknown"), "source": src}
        for b in sorted(p.name for p in d.iterdir() if p.is_dir() and not p.name.startswith(".")):
            pl = d / b / "placed.kicad_pcb"
            if not (DATA / b).exists():
                missing.append((run, b, "board not in data/boards/placement (not in place-v1)"))
                continue
            if b not in rows:
                missing.append((run, b, "no stored row"))
                continue
            if not pl.exists():
                missing.append((run, b, "no placed.kicad_pcb"))
                continue
            if b not in ref:
                ref[b] = stat(DATA / b / "reference.kicad_pcb", b)
            s = stat(pl, b)
            t = rows[b].get("tiers", {})
            det = t.get("detail", {})
            req = det.get("required")
            t2 = t.get("T2_legal_completion")
            lost = round((1 - t2) * req) if (t2 is not None and req) else None
            w = (rows[b].get("router") or {}).get("wall_s")
            bud = ir.get("budget_s")
            row = {"run": run, "board": b, "required": req, "T2": t2, "lost": lost, "T1": t.get("T1_shorts"),
                   "T3": t.get("T3_drc_errors"), "runtime_s": w,
                   "cap": (w >= .95 * bud) if (w is not None and bud) else None,
                   "unrouted": det.get("unconnected_legal"), "deleted": det.get("deleted_copper")}
            for k in STAT:
                row[k] = s[k]
                row[k + "_ratio"] = s[k] / ref[b][k] if ref[b][k] else None
            table.append(row)
    rat = [k + "_ratio" for k in STAT]
    cols = ["run", "board", "required", "T2", "lost", "T1", "T3", "runtime_s", "cap", "unrouted", "deleted"] + list(STAT) + rat
    with open(OUT / "table.tsv", "w") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(cols)
        for r in table:
            w.writerow([round(r[c], 4) if isinstance(r[c], float) else r[c] for c in cols])
    summ = {"label": "informational (builder; no routing)", "procedure": proc, "rows": len(table),
            "missing": [list(m) for m in missing]}
    within = {}
    for run in RUNS:
        rs = [r for r in table if r["run"] == run and r["T2"] is not None]
        loss = [r for r in rs if r["T2"] < 1]
        o = {"rows": len(rs), "rows_T2_lt_1": len(loss)}
        for c in rat:
            xs = [r[c] for r in rs]
            o[c] = {"n": len(rs), "auc_T2lt1": auc(xs, [r["T2"] < 1 for r in rs]),
                    "spearman_lost": spearman(xs, [r["lost"] for r in rs])}
        if len(loss) < 5:
            o["note"] = "too few to say"
        within[run] = o
    summ["within_run"] = within
    same = {}
    for run, p in proc.items():
        if "unknown" not in (p["commit"], p["budget_s"], p["seed"]):
            same.setdefault((p["commit"], p["budget_s"], p["seed"]), []).append(run)
    # within-board pairs across same-procedure runs
    pairs = {c: [] for c in rat}
    for runs in same.values():
        for i, ra in enumerate(runs):
            for rb in runs[i + 1:]:
                A = {r["board"]: r for r in table if r["run"] == ra}
                B = {r["board"]: r for r in table if r["run"] == rb}
                for b in set(A) & set(B):
                    for c in rat:
                        pairs[c].append((A[b][c], A[b]["lost"], B[b][c], B[b]["lost"]))
    summ["same_procedure_groups"] = [list(v) for v in same.values()]
    summ["within_board_pairs"] = {c: dict(zip(("k", "n", "p"), sign_count(v))) for c, v in pairs.items()}
    v2 = [r for r in table if r["run"] == "placement-v2-place-v1-draft"]
    top = sorted(v2, key=lambda r: -(r["lost"] or 0))[:5]
    summ["top5_loss_v2"] = [{"board": r["board"][:28], "lost": r["lost"], "T2": r["T2"],
                             **{c: round(r[c], 3) for c in rat}} for r in top]
    json.dump(summ, open(OUT / "summary.json", "w"), indent=1, default=float)
    ctl = {"human_ratios": {r["board"][:30]: {c: round(r[c], 4) for c in rat} for r in table if r["run"] == RUNS[0]}}
    cv = {x["board"]: x for x in csv.DictReader(open(R / "runs/builder/placement-v3/compare_v3.tsv"), delimiter="\t")}
    worst = {"gap_med": 0.0, "rudy_peak": 0.0, "rudy_p95": 0.0}
    n = 0
    for b in cv:
        pl = R / "runs/builder/placement-v3" / b / "placed.kicad_pcb"
        if not pl.exists():
            continue
        s = stat(pl, b)
        n += 1
        for k in worst:
            worst[k] = max(worst[k], abs(round(s[k], 3) - round(float(cv[b][k + "_v"]), 3)))
    ctl["v3_vs_compare_v3"] = {"boards": n, "max_abs_diff_3dp": worst}
    json.dump(ctl, open(OUT / "control.json", "w"), indent=1)
    print(json.dumps({"rows": len(table), "missing": len(missing), "control": ctl["v3_vs_compare_v3"]}))


if __name__ == "__main__":
    main()
