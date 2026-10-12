"""pcb-uls7 step 3: lists + summary.json from per.json (written by pv2_input_errors.py). Prints <=20 lines."""
import json
from pathlib import Path

O = Path("runs/builder/pv2-input-errors")
per = json.loads((O / "per.json").read_text())
REF = Path("runs/referee/place-v2-release/drc")
V4 = ["placement-v4-place-v2-e7-r1", "placement-v4-place-v2-e7-r2"]
GR = ["grid-place-v2-e7-aa1", "grid-place-v2-e7-aa2b", "grid-place-v2-e7-aa3b"]


def line(run):
    p = per[run]
    n = len(p)
    unclean = [b for b, d in p.items() if not d["clean"]]
    before = [b for b, d in p.items() if not d["clean"] and d["p0_err"] > 0]
    t2one = [b for b in unclean if d_ok(p[b]) and p[b]["T2"] == 1.0]
    still = {b: {"n": d["still"], "classes": d["still_classes"], "of_routed": d["routed_err"]}
             for b, d in p.items() if d["still"] > 0}
    only = [b for b, d in p.items() if d["routed_err"] > 0 and d["still"] == d["routed_err"]]
    t1 = {b: d["T1"] for b, d in p.items() if (d["T1"] or 0) > 0}
    return {"boards": n, "p0_ok": sum(bool(d["P0_ok"]) for d in p.values()), "clean": n - len(unclean),
            "unclean": len(unclean), "unclean_with_p0_error": len(before), "unclean_T2_1": t2one,
            "boards_with_p0_error_still_in_routed": still, "only_errors_are_p0_errors": only, "T1_gt0": t1}


def d_ok(d):
    return d["T2"] is not None


out = {r: line(r) for r in V4 + GR}
(O / "lists.json").write_text(json.dumps(out, indent=1))
r2 = out[V4[1]]
sh = {r: sum(1 for ln in (O / "pairs.tsv").read_text().splitlines()[1:]
             if ln.split("\t")[0] == r and ln.split("\t")[2] == "p0" and ln.split("\t")[3] == "shorting_items"
             and ln.split("\t")[8] == "PLACER-MADE") for r in V4 + GR}
sh_boards = sorted({ln.split("\t")[1] for ln in (O / "pairs.tsv").read_text().splitlines()[1:]
                    if ln.split("\t")[0] in V4 and ln.split("\t")[3] == "shorting_items"
                    and ln.split("\t")[8] == "PLACER-MADE"})
word = "PLACER-SHORT" if sh_boards else ("PLACER-ERRORS" if len(r2["only_errors_are_p0_errors"]) >= 2 else "INPUT-CLEAN")
summ = {"informational": True, "word": word, "placer_made_shorting_pairs_p0": sh, "placer_short_boards_v4": sh_boards,
        "v4_runs": {r: {k: v for k, v in out[r].items() if k not in ("boards_with_p0_error_still_in_routed",)} for r in V4},
        "grid_runs_context": {r: {k: out[r][k] for k in ("p0_ok", "clean", "unclean", "unclean_with_p0_error")} for r in GR},
        "files": ["table.tsv", "pairs.tsv", "lists.json", "per.json", "summary.json"]}
(O / "summary.json").write_text(json.dumps(summ, indent=1))
print(word, sh_boards, sh)
for r in V4:
    o = out[r]
    print(r[-2:], {k: o[k] for k in ("boards", "p0_ok", "clean", "unclean", "unclean_with_p0_error")},
          "T1>0", o["T1_gt0"])
    print("  T2=1 unclean:", len(o["unclean_T2_1"]), " p0err-still:", {b: v["n"] for b, v in
                                                                     o["boards_with_p0_error_still_in_routed"].items()})
    print("  only-p0-errors:", o["only_errors_are_p0_errors"])
