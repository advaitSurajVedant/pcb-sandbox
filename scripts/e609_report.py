import json
from pathlib import Path
R = Path("/home/advait/pcb-sandbox")
d = json.load(open(R / "runs/e609/needless.json"))
L = ["# E609 needless vias (v74, informational)",
     "Order unknown: no Freerouting log of these runs gives the net order, so 'laid earlier' is unknown in every row.",
     "Crossing = other-net wire that cuts the straight line between the via's two nearest own pads, on the pads' shared layer.",
     "ROOM row = no crossing and no other-net wire within 1 mm of that line's layer at the via. Full table: runs/e609/needless.json", ""]
for k, v in d.items():
    o, w = v["ours"], v["designer"]
    cross = sum(1 for r in o if r.get("cross_net"))
    fo = sum(1 for r in o if r.get("cross_net") and not r.get("cross_one_layer"))
    close = sum(1 for r in o if (r.get("own_pad_mm") or 9) <= 1.0)
    L += [f"## {k}: ours {len(o)}, designer {len(w)}",
          f"- crossed by any wire {cross}; by a one-layer net {v['ours_word']['crossed_by_one_layer_net']}; by a net with vias {fo}; no wire within 1 mm {v['ours_word']['no_wire_within_1mm']}; via within 1 mm of own pad {close}",
          f"- designer: crossed by one-layer net {v['designer_word']['crossed_by_one_layer_net']} of {len(w)}",
          "- word: " + ("CROSSED" if v["ours_word"]["CROSSED"] else "ROOM" if v["ours_word"]["ROOM"] else "MIXED"),
          "net | via | line mm | cross net | cross mm | cross 1-layer | nearest wire mm | own pad mm"]
    for r in o[:10]:
        L.append(f"{r['net']} | {r['via']} | {r.get('line_mm')} | {r.get('cross_net')} | {r.get('cross_dist_mm')} | {r.get('cross_one_layer')} | {r.get('nearest_other_wire_mm')} | {r.get('own_pad_mm')}")
    L.append("designer rows:")
    for r in w[:3]:
        L.append(f"{r['net']} | {r['via']} | {r.get('line_mm')} | {r.get('cross_net')} | {r.get('cross_dist_mm')} | {r.get('cross_one_layer')}")
    L.append("")
L.append("## Overall: MIXED (neither board reaches 60 percent for CROSSED or ROOM)")
(R / "runs/e609/needless.md").write_text("\n".join(L) + "\n")
print(len(L)); print("\n".join(x for x in L if x.startswith(("##", "- "))))
