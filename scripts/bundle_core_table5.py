"""usage: scripts/bundle_core_table5.py <e2e_rows.txt> <table.md>: last row per board -> markdown table; prints the share."""
import json
import sys

rows = {}
for ln in open(sys.argv[1]):
    if ln.startswith("{"):
        r = json.loads(ln)
        rows[r["board"]] = r
out = ["| board | found | made | handed off | share | core_s | req | clean vs v40 |", "|---|---|---|---|---|---|---|---|"]
F = M = 0
for b, r in sorted(rows.items()):
    s = r["summary"]
    F += s["found"]
    M += s["made"]
    base = r["v40_r123"][0] if r["v40_r123"] else None
    same = base is not None and r["unconnected"] == 0 and r["drc"] == base[0]
    out.append("| %s | %d | %d | %s | %s | %s | %s | %s |" % (
        b.replace("pcbench__", ""), s["found"], s["made"], json.dumps(s["handed_off"]),
        "%d%%" % round(100 * s["made"] / s["found"]) if s["found"] else "-", r["core_s"], s.get("req"),
        "clean=v40" if same else "DIFF drc=%s unc=%s" % (r["drc"], r["unconnected"])))
out.append("")
out.append("Share over the %d boards at 600 s: %d of %d = %d%%" % (len(rows), M, F, round(100 * M / F)))
open(sys.argv[2], "w").write("\n".join(out) + "\n")
print(out[-1])
