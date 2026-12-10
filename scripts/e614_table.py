"""E614 step 1: rows_*.jsonl -> runs/e614/step1.md and step1.json (word on line 1)."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "runs/e614"
BOARDS = ["P8000", "srambo", "tiny-8088"]


def bin_of(l):
    return "<10" if l < 10 else "10-30" if l < 30 else "30-60" if l < 60 else ">60"


def agg(rs):
    fo = [r for r in rs if r.get("found")]
    dp = [r for r in fo if r.get("drc_pass")]
    return {"nets": len(rs), "found": len(fo), "laid_with_via": sum(1 for r in fo if r["vias"]), "drc_pass": len(dp),
            "legs": sum(r["stats"]["legs"] for r in rs), "legs_in_found": sum(r["stats"]["legs"] for r in fo)}


def pct(a, b):
    return round(100 * a / b, 1) if b else 0.0


res, allrows, ok = {}, [], True
for b in BOARDS:
    rows = [json.loads(l) for l in (OUT / f"rows_{b}.jsonl").open()]
    allrows += [dict(r, board=b) for r in rows]
    a = agg(rows)
    f41 = agg([r for r in rows if r["kind"] == "failed41"])
    a["found_pct"], a["drc_pass_pct_of_found"] = pct(a["found"], a["nets"]), pct(a["drc_pass"], a["found"])
    res[b] = {"all": a, "failed41": f41}
    if a["found_pct"] < 80 or a["drc_pass_pct_of_found"] < 80:
        ok = False
f_all = agg([r for r in allrows if r["kind"] == "failed41"])
f_pct = pct(f_all["found"], f_all["nets"])
if f_pct < 60:
    ok = False
word = "GATE-PASS" if ok else "GATE-FAIL"
nf = [r for r in allrows if not r.get("found")]
drc = {}
for r in allrows:
    if r.get("found"):
        for k, v in r["new_drc"].items():
            drc[k] = drc.get(k, 0) + v
nodrc = {}
for r in allrows:
    if r.get("found") and r["new_drc"]:
        for k in r["new_drc"]:
            nodrc[k] = nodrc.get(k, 0) + 1
L = [word, "", "informational, offline, stored v74 boards, Freerouting one net at a time, other wires fixed; rule: vias forbidden "
     "(own class with no usable via padstack), NOT one layer. 30 s cap per call.", "",
     "| board | nets | found | found % | laid with via | DRC-pass of found | DRC-pass % | legs (total / in found nets) |",
     "|---|---|---|---|---|---|---|---|"]
for b in BOARDS:
    a = res[b]["all"]
    L.append(f"| {b} | {a['nets']} | {a['found']} | {a['found_pct']} | {a['laid_with_via']} | {a['drc_pass']} | "
             f"{a['drc_pass_pct_of_found']} | {a['legs']} / {a['legs_in_found']} |")
L += ["", f"Failed-41 row (nets of the legs the grid tool failed, 0-via nets): nets {f_all['nets']}, found {f_all['found']} "
      f"({f_pct} %), DRC-pass {f_all['drc_pass']}, legs {f_all['legs']} / {f_all['legs_in_found']} in found nets.", "",
      "| board | failed-41 nets | found | DRC-pass |", "|---|---|---|---|"]
for b in BOARDS:
    f = res[b]["failed41"]
    L.append(f"| {b} | {f['nets']} | {f['found']} | {f['drc_pass']} |")
L += ["", "Failed-41 by length of the failing leg (mm):", "", "| bin | nets | found | DRC-pass |", "|---|---|---|---|"]
for bn in ["<10", "10-30", "30-60", ">60"]:
    rs = [r for r in allrows if r["kind"] == "failed41" and bin_of(r.get("failed_len") or 0) == bn]
    a = agg(rs) if rs else {"nets": 0, "found": 0, "drc_pass": 0}
    L.append(f"| {bn} | {a['nets']} | {a['found']} | {a['drc_pass']} |")
L += ["", f"Not laid: {len(nf)} nets. Laid with via: {sum(1 for r in allrows if r.get('found') and r['vias'])}.",
      f"New DRC marks by type (found nets, nets affected): {json.dumps(nodrc)}", f"New DRC marks by type (count): {json.dumps(drc)}"]
(OUT / "step1.md").write_text("\n".join(L) + "\n")
(OUT / "step1.json").write_text(json.dumps({"word": word, "boards": res, "failed41": f_all, "failed41_pct": f_pct,
                                            "new_drc_nets": nodrc, "new_drc_count": drc}, indent=1))
print("\n".join(L[:22]))
