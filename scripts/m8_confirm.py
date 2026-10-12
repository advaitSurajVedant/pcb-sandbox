"""pcb-vhyw item 2: fresh routes of side I (stored icm4 placement, control) and X (icm8 placement) on the placed boards.

usage:
  uv run python scripts/m8_confirm.py wave N      N in 1..8 (rep = (N-1)//4+1, board group = (N-1)%4; 2 boards x 2 sides)
  python3 scripts/m8_confirm.py table             write table.tsv and summary.json from what exists
Same route call, wave and read functions as scripts/pc2_confirm.py (OUT, SIDES and the placed-board source are swapped).
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import m8_lib as L  # noqa: E402
import pc2_confirm as P  # noqa: E402

OUT = ROOT / "runs/builder/margin8"
P.OUT = OUT
P.SIDES = ("I", "X")


def _boards():
    item = json.load(open(OUT / "item0.json"))["boards"]
    return {b: {"I": e["I"], "X": e["X"], **e} for b, e in item.items() if e.get("placed")}


# pc2_confirm.wave reads item0.json["boards"][b][s] for the placed board path; item0.json here has I and X paths
# (X relative to ROOT), so P.boards() must list only placed boards. Patch both.
P.boards = lambda: list(_boards())


def table():
    item = json.load(open(OUT / "item0.json"))["boards"]
    allb = list(item)
    rows, classes, per = [], [], {}
    mean = lambda xs: sum(xs) / len(xs) if xs else None
    dsum = 0.0
    zero = []
    for b in allb:
        e = item[b]
        if not e.get("placed"):
            classes.append("OUT")
            rows.append([b] + [""] * 8 + ["", "NOT-PLACED: " + e.get("not_placed_reason", "")])
            continue
        vals = {s: [P.read(OUT / b / ("%s-r%d" % (s, r))) for r in (1, 2)] for s in ("I", "X")}
        opens = {s: [v["open"] for v in vals[s] if v and v["counted"]] for s in vals}
        t2 = {s: [v["T2"] for v in vals[s] if v and v["counted"]] for s in vals}
        c = L.xclass(opens["X"], opens["I"])
        classes.append(c)
        per[b] = c
        if len(opens["X"]) == 2 and max(opens["X"]) == 0:
            zero.append(b)
        dt = (mean(t2["X"]) - mean(t2["I"])) if t2["X"] and t2["I"] else None
        if dt is not None and c != "OUT":
            dsum += dt
        f = lambda v: "" if not v else ("%s%s" % (v["open"], "" if v["counted"] else "*"))
        g = lambda v: "" if not v or v["T2"] is None else "%.4f" % v["T2"]
        rows.append([b, f(vals["I"][0]), f(vals["I"][1]), f(vals["X"][0]), f(vals["X"][1]),
                     g(vals["I"][0]), g(vals["I"][1]), g(vals["X"][0]), g(vals["X"][1]),
                     "/".join(str(x["load1"]) if x else "" for x in vals["I"] + vals["X"]),
                     c + ("" if dt is None else "  dT2(X-I)=%.4f" % dt)])
    hdr = ["board", "I_r1", "I_r2", "X_r1", "X_r2", "T2_I_r1", "T2_I_r2", "T2_X_r1", "T2_X_r2", "load1_I1/I2/X1/X2",
           "class"]
    rows = [r + [""] * (len(hdr) - len(r)) if len(r) < len(hdr) else r for r in rows]
    with open(OUT / "table.tsv", "w") as fh:
        w = csv.writer(fh, delimiter="\t")
        w.writerow(hdr)
        w.writerows([r[:len(hdr)] for r in rows])
    wd, n, xh, xr, ov = L.word_b(classes)
    s = {"informational": True, "word_B": wd, "n": n, "X-HOLDS": xh, "X-REVERSED": xr, "OVERLAP": ov,
         "X_zero_on_both_routes": zero, "sum_dT2_X_minus_I": round(dsum, 4), "per_board": per,
         "note": "* in table = route not counted (rc, missing value or LOADED wave)"}
    json.dump(s, open(OUT / "summary.json", "w"), indent=1)
    print(json.dumps({k: s[k] for k in ("word_B", "n", "X-HOLDS", "X-REVERSED", "OVERLAP", "sum_dT2_X_minus_I")}))


if __name__ == "__main__":
    if sys.argv[1] == "wave":
        P.wave(int(sys.argv[2]))
    else:
        table()
