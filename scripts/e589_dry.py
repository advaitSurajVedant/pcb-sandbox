"""E589 dry.md writer from runs/e589/plan.json."""
import json
p = json.load(open("runs/e589/plan.json"))
L = ["# E589 dry run (no routing). Settings: %s (icm4 dropped: PIN-DES icm4 == state0, ic-margin acts on free parts only; ch0.7 used in ALL arms)" % ",".join(p["settings"]), ""]
for k, b in p["boards"].items():
    L.append("## %s: %d big parts (>8 signal pads, free), %d differ from the designer (offset > 1 mm or other turn)" % (k, len(b["big"]), b["n_differ"]))
    for r, v in b["ours_v_designer"].items():
        L.append("- %s: offset %s mm, turn %s deg%s" % (r, v.get("offset_mm"), v.get("turn"), ", other side" if v.get("side_differs") else ""))
    if b.get("des_nudged"):
        L.append("- PIN-DES P0 repair tried: nudges %s (still failing)" % json.dumps(b["des_nudged"]))
    L.append("- layouts pairwise different (parts differing, per arm): %s" % json.dumps(b["pairwise_differ"]))
    L.append("")
    L.append("| arm | setting | P0 | pinned exact | parts differ from FREE | route |")
    L.append("|---|---|---|---|---|---|")
    for x in p["layouts"]:
        if x["board"].startswith(k[:3]) or (k == "120ch" and x["board"].startswith("kitspace_120")) or (k == "bobc" and x["board"].startswith("bobc")) or (k == "exg" and x["board"].startswith("OpenH")):
            if (k == "120ch") != x["board"].startswith("kitspace_120") or (k == "bobc") != x["board"].startswith("bobc") and k != "exg" and k != "120ch":
                continue
            L.append("| %s | %s | %s | %s | %s | %s %s |" % (x["arm"], x["setting"], "pass" if x["p0"] else "FAIL", x.get("pin_exact"),
                     x.get("differs_from_free", "-"), "yes" if x.get("route") else "no", "" if x["p0"] else x["p0_reasons"][0]))
    L.append("")
L += ["## Verdicts",
      "- bobc: all 9 layouts P0 legal, distinct, pinned parts exact. Routable: 9.",
      "- exg: FREE 3 and PIN-OURS 3 legal and distinct. PIN-DES: U7, U8, U9 at the designer's poses overlap fixed P19 (pad box 52.6 mm2; the designer's own board fails our P0 the same way, runs/e584/p0_designer_exg.md) and nudging to 1.5 mm does not clear it. With U1 already at E584's nearest pose that is 4 parts > 2: STOP rule, PIN-DES arms of ExG NOT launched (marked not routed). The ExG PIN-DES v PIN-OURS gap cannot be read without lead's decision (e.g. waive the pad-box rule for these parts, or pin only U1,U5,U6).",
      "- 120ch: no free part has > 8 signal pads (its big parts are in the fixed list), so 0 big parts differ (< 3): PIN arms identical to FREE, not routed, no vote. FREE routed.",
      "- Routable layouts: bobc 9, exg 6, 120ch 3 = 18 (plan.json 'route' flag)."]
open("runs/e589/dry.md", "w").write("\n".join(L) + "\n")
print(sum(1 for x in p["layouts"] if x.get("route")))
