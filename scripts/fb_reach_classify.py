"""pcb-sw8s: class rule and table. The rule (fixed in the bead before any row):
per board S = sum of added over stock replays, I = same for island.
HARM: I < S, or an island replay ends with more shorts or more DRC errors than the record's fallback.before
      while no stock replay does.  REACH: not HARM and I > S.  SAME: not HARM and I == S.
usage: fb_reach_classify.py -> runs/builder/fallback-reach/table.tsv, summary.json"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/fallback-reach"


def classify(stock: list, island: list, before: list) -> str:
    """stock/island: lists of {'added', 'after': [shorts, errors, unconnected]}; before: record's
    (shorts, unconnected, errors) tuple as stored."""
    s = sum(r["added"] or 0 for r in stock)
    i = sum(r["added"] or 0 for r in island)
    b_shorts, b_err = before[0], before[2]

    def worse(r):
        a = r["after"]
        return a[0] is not None and (a[0] > b_shorts or a[1] > b_err)
    if i < s or (any(worse(r) for r in island) and not any(worse(r) for r in stock)):
        return "HARM"
    return "REACH" if i > s else "SAME"


def main():
    sub = sys.argv[1] if len(sys.argv) > 1 else "rows"   # rows | rows_d90 (supplement)
    need = 5 if sub == "rows" else 2
    suffix = "" if sub == "rows" else "_" + sub
    rows = [json.loads(p.read_text()) for p in sorted((OUT / sub).glob("*.json"))]
    lines = ["suite\tboard\ttried\twitness\trecord_before\trebuilt\tS\tI\tclass\tstock_wall_s\tisland_wall_s\tdeadline_hits\tdeadline_s"]
    cnt = {}
    gain = {}
    for r in sorted(rows, key=lambda r: (r["suite"], r["board"])):
        suite = r["suite"]
        c = cnt.setdefault(suite, {"REACH": 0, "HARM": 0, "SAME": 0, "NO INPUT": 0, "NOT RUN": 0})
        if r["witness"] != "pass":
            c["NO INPUT"] += 1
            lines.append("\t".join([suite, r["board"], str(r["tried"]), "FAIL " + str(r.get("error", "")),
                                    str(r["record_before"]), str(r.get("rebuilt")), "", "", "NO INPUT", "", "", "", ""]))
            continue
        st = [x for x in r["replays"] if x["mode"] == "stock" and "error" not in x]
        isl = [x for x in r["replays"] if x["mode"] == "island" and "error" not in x]
        if len(st) < need or len(isl) < need:
            c["NOT RUN"] += 1
            lines.append("\t".join([suite, r["board"], str(r["tried"]), "pass", str(r["record_before"]), str(r["rebuilt"]),
                                    "", "", "REPLAY ERROR", "", "", "", ""]))
            continue
        cl = classify(st, isl, r["record_before"])
        c[cl] += 1
        S = sum(x["added"] or 0 for x in st)
        I = sum(x["added"] or 0 for x in isl)
        if cl == "REACH":
            gain.setdefault(suite, []).append((r["board"], (I - S) / need))
        mw = lambda L: round(sum(x["s"] for x in L) / len(L), 1)
        hits = sum(1 for x in st + isl if x["deadline_hit"])
        lines.append("\t".join([suite, r["board"], str(r["tried"]), "pass", str(r["record_before"]), str(r["rebuilt"]),
                                str(S), str(I), cl, str(mw(st)), str(mw(isl)), str(hits), str(r["deadline_s"])]))
    (OUT / f"table{suffix}.tsv").write_text("\n".join(lines) + "\n")
    summ = {"counts": cnt, "reach_boards": {k: v for k, v in gain.items()}}
    (OUT / f"summary{suffix}.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ["counts"]))


if __name__ == "__main__":
    main()
