"""E590 read: opens at 60 s, 180 s, 10% of budget (last Freerouting pass at or before the cut, picked arm) vs final opens.
usage: e590_read.py [rows.jsonl]  (default runs/e590/rows.jsonl); per-row dir runs/e590/out/<board>/<arm>-<setting>[-proof]/
Validity: final opens within 8 of the layout's own E589 row (runs/e589/rows.jsonl); outside = flagged, dropped from Spearman.
within6 = the 6 non-designer layouts (arm != PIN-DES)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CLUSTER_NOTE = ("SHORT-OK here means only 'coarse: separates layouts ~20+ opens apart, one board', never fine ranking "
                "(within-6 Spearman ~0.69 arises from cluster split alone).")


def rank(v):
    o = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    if len(x) < 4:
        return None
    a, b = rank(x), rank(y)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    da = sum((p - ma) ** 2 for p in a) ** .5
    db = sum((q - mb) ** 2 for q in b) ** .5
    return None if da == 0 or db == 0 else round(num / (da * db), 3)


def picked_passes(d):
    """Passes of the picked arm: router.log line with 'picked' names A or B; else the arm ending with fewest unrouted."""
    ps = [json.loads(x) for x in open(d / "fr_passes.jsonl")] if (d / "fr_passes.jsonl").is_file() else []
    arms = {}
    for p in ps:
        parts = p["file"].split("/")
        arms.setdefault(parts[2] if len(parts) > 3 else "?", []).append(p)
    pick = None
    rl = d / "router.log"
    if rl.is_file():
        for ln in rl.read_text(errors="ignore").splitlines():
            if "picked" in ln:
                tail = ln.split("picked", 1)[1]
                for a in arms:
                    if ("arm %s" % a) in tail or ("=%s" % a) in tail or (" %s " % a) in (tail + " "):
                        pick = a
    if pick is None and arms:
        pick = min(arms, key=lambda a: arms[a][-1]["unrouted"])
    return pick, arms.get(pick, [])


def at(ps, cut):
    v = [p["unrouted"] for p in ps if p["t_s"] <= cut]
    return v[-1] if v else None


def main():
    f = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "runs/e590/rows.jsonl"
    proof = f.name.endswith("proof.jsonl")
    ref = {}
    e589 = ROOT / "runs/e589/rows.jsonl"
    if e589.is_file():
        for r in map(json.loads, open(e589)):
            ref[(r["board"], r["arm"], r["setting"])] = r["opens"]
    rows = []
    for r in map(json.loads, open(f)):
        d = ROOT / "runs/e590/out" / r["board"] / ("%s-%s%s" % (r["arm"], r["setting"], "-proof" if proof else ""))
        pick, ps = picked_passes(d)
        cuts = {"60s": 60.0, "180s": 180.0, "10pct": 0.1 * r["budget_s"]}
        e = ref.get((r["board"], r["arm"], r["setting"]))
        valid = e is not None and r["opens"] is not None and abs(r["opens"] - e) <= 8
        row = {"layout": "%s-%s" % (r["arm"], r["setting"]), "arm": r["arm"], "final": r["opens"], "e589": e,
               "valid": valid, "pick": pick}
        for c, t in cuts.items():
            row[c] = at(ps, t)
        rows.append(row)
    sp = {}
    for name, sel in (("all9", lambda r: r["valid"]), ("within6", lambda r: r["valid"] and r["arm"] != "PIN-DES")):
        s = [r for r in rows if sel(r)]
        for c in ("60s", "180s", "10pct"):
            t = [r for r in s if r[c] is not None]
            sp["%s/%s" % (name, c)] = {"n": len(t), "rho": spearman([r[c] for r in t], [r["final"] for r in t])}
    for r in rows:
        print(json.dumps(r))
    print(json.dumps({"spearman": sp, "flagged": [r["layout"] for r in rows if not r["valid"]], "note": CLUSTER_NOTE}))


if __name__ == "__main__":
    main()
