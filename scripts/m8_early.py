"""pcb-vhyw items 1 and 3 (no routing).
usage: python3 scripts/m8_early.py a   -> stored 28 routes (S vs I), writes runs/builder/margin8/early.tsv, wordA.json
       python3 scripts/m8_early.py x   -> new 28 logs (I vs X), appends to early.tsv, writes item3.json"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import m8_lib as L  # noqa: E402

OUT = ROOT / "runs/builder/margin8"
OLD = ROOT / "runs/builder/pool-confirm2"
BOARDS = list(json.load(open(OLD / "item0.json"))["boards"])


def route_info(d):
    """d = a route dir with wd/. Returns dict or None."""
    log = d / "wd/fr-work/freerouting.log"
    if not log.exists():
        return None
    ps = L.parse_log(open(log, errors="replace").read().splitlines())
    if ps is None:
        return None
    rl = json.load(open(d / "wd/router.log"))
    rj = json.load(open(d / "wd/row.json"))
    stages = {k: v["s"] for k, v in rl.items() if isinstance(v, dict) and isinstance(v.get("s"), (int, float))}
    return {"passes": len(ps), "last_s": round(ps[-1][0], 1) if ps else None,
            "u": {t: L.u_at(ps, t) for t in L.T_LIST},
            "fr_unrouted": (rl.get("fr_final") or {}).get("unrouted"), "total_s": rl.get("total_s"),
            "stages": stages, "open": rj.get("tiers", {}).get("detail", {}).get("unconnected_legal")}


def rows_for(root, sides, boards):
    rows, info = [], {}
    for b in boards:
        for s in sides:
            for r in (1, 2):
                d = root / b / ("%s-r%d" % (s, r))
                i = route_info(d)
                info[(b, s, r)] = i
                if i is None:
                    continue
                rows.append([b, s, r, i["passes"], i["last_s"]] + [i["u"][t] for t in L.T_LIST] +
                            [i["fr_unrouted"], i["total_s"], i["open"]])
    return rows, info


def classes(info, boards, a, b_, t):
    """a = side expected to be lower (I in the S/I reading, X in the I/X reading)."""
    out = {}
    for b in boards:
        av = [info[(b, a, r)]["u"][t] if info.get((b, a, r)) else None for r in (1, 2)]
        bv = [info[(b, b_, r)]["u"][t] if info.get((b, b_, r)) else None for r in (1, 2)]
        out[b] = L.early_class(av, bv)
    return out


HDR = ["board", "side", "route", "passes", "last_pass_s", "u30", "u60", "u90", "u120", "fr_final_unrouted",
       "total_s", "scorer_open"]


def main():
    mode = sys.argv[1]
    if mode == "a":
        rows, info = rows_for(OLD, ("S", "I"), BOARDS)
        final = {}
        for ln in open(OLD / "table.tsv").read().splitlines()[1:]:
            c = ln.split("\t")
            final[c[0]] = c[10]
        early = {t: classes(info, BOARDS, "I", "S", t) for t in L.T_LIST}
        w, ts, agree, rev = L.word_a(final, early)
        short = [(k, i["total_s"], i["stages"]) for k, i in info.items() if i and i["last_s"] is not None and i["last_s"] < 60]
        big = {}
        for k, tot, st in short:
            for name, sec in st.items():
                big[name] = big.get(name, 0) + sec
        res = {"word_A": w, "t_star": ts, "agree": agree, "early_reversed": rev, "n_final_holds": sum(1 for c in final.values() if c == "HOLDS"),
               "early_classes": {str(t): early[t] for t in early}, "last_pass_before_60s": len(short),
               "of": sum(1 for i in info.values() if i), "their_total_s": [t for _, t, _ in short],
               "stage_seconds_sum_on_those": {k: round(v, 1) for k, v in sorted(big.items(), key=lambda x: -x[1])},
               "informational": True}
        with open(OUT / "early.tsv", "w") as fh:
            wr = csv.writer(fh, delimiter="\t")
            wr.writerow(HDR)
            wr.writerows(rows)
        json.dump(res, open(OUT / "wordA.json", "w"), indent=1)
        print(json.dumps({k: res[k] for k in ("word_A", "t_star", "agree", "early_reversed", "last_pass_before_60s", "of")}))
    else:
        item = json.load(open(OUT / "item0.json"))["boards"]
        bs = [b for b in BOARDS if item[b].get("placed")]
        rows, info = rows_for(OUT, ("I", "X"), bs)
        wa = json.load(open(OUT / "wordA.json"))
        t_ = wa["t_star"] or 60
        out = {"t_used": t_, "t_star": wa["t_star"], "boards": {}}
        eq = 0
        early = classes(info, bs, "X", "I", t_)
        tbl = {}
        for ln in open(OUT / "table.tsv").read().splitlines()[1:]:
            c = ln.split("\t")
            tbl[c[0]] = c[-1] if False else c[0]
        fin = json.load(open(OUT / "summary.json"))["per_board"]
        for b in bs:
            e = early[b]
            f = fin.get(b)
            fe = {"X-HOLDS": "X-HOLDS", "X-REVERSED": "X-REVERSED", "OVERLAP": "OVERLAP", "OUT": "OUT"}[f] if f else None
            em = {"HOLDS": "X-HOLDS", "REVERSED": "X-REVERSED", "OVERLAP": "OVERLAP", "OUT": "OUT"}[e]
            out["boards"][b] = {"early": em, "final": fe}
            eq += int(em == fe)
        out["early_equals_final"] = eq
        out["of"] = len(bs)
        with open(OUT / "early.tsv", "a") as fh:
            wr = csv.writer(fh, delimiter="\t")
            wr.writerows(rows)
        json.dump(out, open(OUT / "item3.json", "w"), indent=1)
        print(json.dumps({"t_used": t_, "early_equals_final": eq, "of": len(bs)}))


if __name__ == "__main__":
    main()
