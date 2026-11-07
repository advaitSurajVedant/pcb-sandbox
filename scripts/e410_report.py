import json
s2 = json.load(open("runs/builder/e409/s2.json"))
out = ["# E410 s1: via rules + retry orders on NunchukRF lifted squares (informational)", "",
       "Rules: hole-to-hole vs every pad/via hole (0.25), via-to-edge (0.3 + via radius); orders: e409, longest, shortest, failed-first (best kept).", "",
       "| sq | todo | laid E409 | laid E410 | KiCad opens before->after | new DRC | order tried |", "|---|---|---|---|---|---|---|"]
for i in (0, 1, 2):
    a = json.load(open("runs/builder/e409/w%d.json" % i)); b = json.load(open("runs/builder/e410/w%d.json" % i))
    out.append("| w%d | %d | %d | %d | %d -> %d | %s | %s |" % (i, a["todo"], a["laid"], b["laid"], a["kicad_unrouted_after"], b["kicad_unrouted_after"], b["new_drc"] or "0", b["orders"]))
out += ["", "Per unlaid net in E409 (type) -> E410:", ""]
for r in s2:
    b = json.load(open("runs/builder/e410/w%d.json" % r["sq"]))
    st = "still unlaid" if r["net"] in b["unlaid"] else "LAID"
    out.append("- w%d %s: E409 alone=%s whole_board=%s hits=%s -> %s" % (r["sq"], r["net"], r["alone"], r["whole_board"], list(r["hits"]) , st))
open("runs/builder/e410/s1.md", "w").write("\n".join(out) + "\n")
print("\n".join(out[:12]))
