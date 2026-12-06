import json
d = json.load(open("runs/e589/plan.json"))
L = ["# E589 dry run 2 (no routing). ExG legal 3-part arms + waived 6-part tiebreak; 120ch dropped",
     "Settings: %s. P0 = our placement check unchanged, except PIN-DES6W: the U7/U8/U9-v-P19 pad-box overlap is waived (waived=true)."
     % ",".join(d["settings"]), "",
     "| board | arm | setting | pinned | P0 | waived | pin exact | differs from FREE | route |", "|---|---|---|---|---|---|---|---|---|"]
for x in d["layouts"]:
    L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        x["board"][:6], x["arm"], x["setting"], len(x["pinned"]) if x["pinned"] else 0, "pass" if x["p0"] else "FAIL",
        "true" if x.get("waived") else "", x.get("pin_exact"), x.get("differs_from_free", "-"), "yes" if x.get("route") else "no"))
L.append("")
for k, b in d["boards"].items():
    L.append("- %s pairwise parts differing between settings, per arm: %s" % (k, json.dumps(b.get("pairwise_differ"))))
w = [x for x in d["layouts"] if x.get("waived")]
for x in w:
    L.append("- waived %s: %s; other P0 failures: %s" % (x["setting"], x["waived_reasons"], x.get("p0_other_reasons")))
L.append("- routable: %d (bobc %d, exg %d)" % (sum(1 for x in d["layouts"] if x.get("route")),
         sum(1 for x in d["layouts"] if x.get("route") and x["board"].startswith("bobc")),
         sum(1 for x in d["layouts"] if x.get("route") and x["board"].startswith("Open"))))
open("runs/e589/dry2.md", "w").write("\n".join(L) + "\n")
print("\n".join(L[4:]) [:2500])
