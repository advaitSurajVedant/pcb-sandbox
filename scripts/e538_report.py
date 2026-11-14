"""E538: collect runs/builder/e538/*/result.json -> report.md + result.json."""
import json
from pathlib import Path
W = Path(__file__).resolve().parents[1] / "runs/builder/e538"
rows = [json.load(open(p)) for p in sorted(W.glob("*/result.json"))]
L = ["# E538 report (informational)", "", "| board | run | secs | unc before>after | T1 | T3 | autopsy causes before>after |", "|--|--|--|--|--|--|--|"]
tot, bad = {}, []
for r in rows:
    b, a = r["before"], r["after"]
    L.append("| %s | %s | %s | %s>%s | %s>%s | %s>%s | %s > %s |" % (r["board"][8:22], r["run"], r["secs"], b["unc"], a["unc"], b["T1"], a["T1"], b["T3"], a["T3"], r["causes_before"], r["causes_after"]))
    k = r["board"][8:22]
    tot[k] = tot.get(k, 0) + b["unc"] - a["unc"]
    if a["T1"] > b["T1"] or a["T3"] > b["T3"] or a["types"] != b["types"] or a["unc"] > b["unc"]:
        bad.append((k, r["run"]))
L += ["", "seed-summed unconnected_legal fall: %s" % tot, "boards with new shorts/DRC/worse: %s" % bad]
al = tot.get("_Aleste-520EX_", 0)
call = "NO-GO" if bad or al < 9 else ("GO" if al >= 24 else "SOME")
L.append("CALL: %s" % call)
(W / "report.md").write_text("\n".join(L) + "\n")
json.dump({"fall": tot, "bad": bad, "call": call, "rows": rows}, open(W / "result.json", "w"), default=str)
print("\n".join(L[-4:]))
