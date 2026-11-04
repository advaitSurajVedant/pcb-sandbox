"""E359 gate reader: python3 router/e359_read.py. Prints PASS/FAIL (<=20 lines), full table to runs/builder/e359/read.json."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1]
GATE = ["Aleste-520EX_aleste", "karabas-nano_karabas-nano-revB", "Control_20Board", "srambo_1_srambo_1"]
ARMS = ("SRT", "SW1T")


def rows(p, arm=None):
    out = {}
    if Path(p).exists():
        for line in Path(p).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if (arm is None or r.get("arm") == arm) and r.get("status", "ok") == "ok":
                    out[r["board"]] = r
    return out


def timing(board, arm):
    try:
        txt = (R / "runs/builder/e359/lay/work" / board / arm / "lay.json").read_text()
        return json.loads(txt.strip().splitlines()[-1]).get("timing") or {}
    except Exception:
        return {}


def pooled(rs, boards=None):
    sel = [r for b, r in rs.items() if boards is None or b in boards]
    d = sum(r["designer_mm"] for r in sel)
    return sum(min(r["kept_mm"], r["designer_mm"]) for r in sel) / d if d else 0.0


def main():
    old = rows(R / "runs/builder/e356/lay/rows.jsonl", "SR6")
    new = {a: rows(R / "runs/builder/e359/lay/rows.jsonl", a) for a in ARMS}
    boards = sorted(set(old) | set(new["SRT"]) | set(new["SW1T"]))
    best, table = {}, []
    for b in boards:
        t = {"board": b, "old_cov": old[b]["coverage"] if b in old else None}
        for a in ARMS:
            r = new[a].get(b)
            if not r:
                continue
            tm = timing(b, a)
            g = tm.get("groups", [])
            t[a] = {"cov": (min(r["kept_mm"], r["designer_mm"]) / r["designer_mm"]) if r.get("designer_mm") else None, "laid": r["groups_laid"], "groups": r["groups"],
                    "unlaid_time": sum(x.get("why") == "time" for x in g),
                    "total_s": tm.get("total_s") or r.get("secs"), "grid_build_s": tm.get("grid_build_s"),
                    "clr_errs": r.get("clr_errs")}
        cand = [new[a][b] for a in ARMS if b in new[a]]
        if cand:
            best[b] = max(cand, key=lambda r: r["laid_mm"])
        table.append(t)
    both = {b for b in boards if b in new["SRT"] and b in new["SW1T"]}
    sel = both or None
    p = {"old_SR6": pooled(old, sel), "SRT": pooled(new["SRT"], sel),
         "SW1T": pooled(new["SW1T"], sel), "BEST": pooled(best, sel)}
    allr = [(a, t["board"], t[a]) for t in table for a in ARMS if a in t]
    tu = [(a, b) for a, b, v in allr if v["unlaid_time"] and (v["total_s"] or 0) < 1200]
    over = [(a, b, v["total_s"]) for a, b, v in allr if (v["total_s"] or 0) > 1200]
    clr = [(a, b, v["clr_errs"]) for a, b, v in allr if b in GATE and v["clr_errs"]]
    n = len(both)

    def ok(c):
        return "PASS" if c else "FAIL"

    c1 = p["SW1T"] >= .20 and p["SW1T"] >= p["SRT"] + .03
    c2 = p["BEST"] >= p["SRT"] + .03
    L = ["E359 read: boards SRT %d SW1T %d both %d/34; pooled old %.3f SRT %.3f SW1T %.3f BEST %.3f"
         % (len(new["SRT"]), len(new["SW1T"]), n, p["old_SR6"], p["SRT"], p["SW1T"], p["BEST"]),
         "%s unlaid-for-time on boards ending <1200 s: %d %s" % (ok(not tu), len(tu), tu[:3]),
         "%s SW1T >=.20 and >= SRT+.03; %s (fallback) BEST >= SRT+.03" % (ok(c1), ok(c2)),
         "%s lay <=1200 s on every board: %d over %s" % (ok(not over), len(over), over[:3]),
         "%s clearance errors on gate boards: %s" % (ok(not clr), clr),
         "%s: %d/34 boards have both arms" % ("COMPLETE" if n == 34 else "PARTIAL", n),
         "board | old | SRT cov laid/groups tot_s | SW1T cov laid/groups tot_s"]

    def f(t, a):
        if a not in t:
            return "-"
        x = t[a]
        c = "-" if x["cov"] is None else "%.3f" % x["cov"]
        return "%s %s/%s %s" % (c, x["laid"], x["groups"], "-" if x["total_s"] is None else x["total_s"])

    for t in table[:13]:
        oc = t["old_cov"]
        L.append("%s | %s | %s | %s" % (t["board"][:24], oc if oc is None else round(oc, 3), f(t, "SRT"), f(t, "SW1T")))
    (R / "runs/builder/e359").mkdir(parents=True, exist_ok=True)
    (R / "runs/builder/e359/read.json").write_text(json.dumps({"pooled": p, "table": table, "gate": L[:6]}, indent=1))
    print("\n".join(L[:20]))


main()
