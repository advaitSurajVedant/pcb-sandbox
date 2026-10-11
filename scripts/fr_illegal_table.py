"""Table 1 for pcb-2zca: per board, from stored router.log + rows.jsonl (read-only).

Writes runs/builder/fr-illegal/table1.tsv and summary.json. Informational.
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
SIDES = {
    "H": ROOT / "runs/eval/place-v1-reference-v21-e6/place-v1",
    "P": ROOT / "runs/eval/placement-v4-place-v1-p1/place-v1",
}
OUT = ROOT / "runs/builder/fr-illegal"
COLS = ["fr_unrouted", "err0", "deleted", "passes", "rr_before", "rr_after",
        "rr_rounds", "remaining_s", "total_s", "final_open", "T2", "note"]


def rows(side):
    out = {}
    for line in (SIDES[side] / "rows.jsonl").read_text().splitlines():
        if line.strip():
            r = json.loads(line)
            out[r["board"]] = r
    return out


def one(side, board, rowd):
    res = dict.fromkeys(COLS, "")
    r = rowd.get(board)
    if r:
        t = r.get("tiers") or {}
        res["T2"] = t.get("T2_legal_completion", "")
        d = t.get("detail") or {}
        res["final_open"] = d.get("unconnected_legal", "")
    lp = SIDES[side] / board / "router.log"
    if not lp.exists():
        res["note"] = "no router.log"
        return res
    lines = [x for x in lp.read_text().splitlines() if x.strip().startswith("{")]
    if not lines:
        res["note"] = "router.log has no json line"
        return res
    d = json.loads(lines[-1])
    res["fr_unrouted"] = (d.get("fr_final") or {}).get("unrouted", "")
    lg = d.get("legalize") or {}
    h = lg.get("history") or []
    res["err0"] = h[0].get("errors", "") if h else ""
    res["deleted"] = lg.get("deleted", "")
    res["passes"] = lg.get("passes", "")
    rr = d.get("reroute") or {}
    res["rr_before"] = json.dumps(rr.get("before", ""))
    res["rr_after"] = json.dumps(rr.get("after", ""))
    res["rr_rounds"] = len(rr.get("rounds") or [])
    res["remaining_s"] = rr.get("remaining_s", "")
    res["total_s"] = d.get("total_s", "")
    if not lg:
        res["note"] = "no legalize key"
    return res


def num(x):
    return x if isinstance(x, (int, float)) else 0


def main():
    ids = json.loads((ROOT / "eval/suites/place-v1.json").read_text())["ids"]
    R = {s: rows(s) for s in SIDES}
    OUT.mkdir(parents=True, exist_ok=True)
    head = ["board"] + [f"{s}_{c}" for s in SIDES for c in COLS]
    lines = ["\t".join(head)]
    tab = {}
    for b in ids:
        rec = {s: one(s, b, R[s]) for s in SIDES}
        tab[b] = rec
        lines.append("\t".join([b] + [str(rec[s][c]) for s in SIDES for c in COLS]))
    (OUT / "table1.tsv").write_text("\n".join(lines) + "\n")
    summ = {
        "boards": len(ids),
        "err0_gt0_H": [b for b in ids if num(tab[b]["H"]["err0"]) > 0],
        "err0_gt0_P": [b for b in ids if num(tab[b]["P"]["err0"]) > 0],
        "deleted_sum_H": sum(num(tab[b]["H"]["deleted"]) for b in ids),
        "deleted_sum_P": sum(num(tab[b]["P"]["deleted"]) for b in ids),
        "missing_log": [[b, s] for b in ids for s in SIDES if tab[b][s]["note"]],
    }
    summ["err0_gt0_both"] = sorted(set(summ["err0_gt0_H"]) & set(summ["err0_gt0_P"]))
    summ["n_H"], summ["n_P"], summ["n_both"] = (len(summ["err0_gt0_H"]),
                                                 len(summ["err0_gt0_P"]),
                                                 len(summ["err0_gt0_both"]))
    summ["final_open_gt0"] = {
        b: tab[b] for b in ids
        if any(num(tab[b][s]["final_open"]) > 0 for s in SIDES)
    }
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps({k: v for k, v in summ.items()
                      if k not in ("err0_gt0_H", "err0_gt0_P", "err0_gt0_both",
                                   "final_open_gt0")}))
    print("final_open>0:", sorted(summ["final_open_gt0"]))


main()
