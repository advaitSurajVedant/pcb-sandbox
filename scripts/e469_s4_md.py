import json
j=json.load(open("runs/builder/e469/s4.json"))
o=["# E469 step 4 (informational): ribbon lanes start at the fan ends, dry fit. No router change, no job.\n",
"## Call: NO-GO\n",
"Failing parts: SMD fit **3/22** (gate >= 17) and pad-hit all layers **117.9 mm** after (gate <= 55.7). Ribbon start - fan end = 0.0 on all 32 touched pins except 2 with no path at all (J5 pad 10, RN5 pad 1), and 6 of 17 ribbon nets (A0..A5) have 0 or 1 touched pins instead of 2, so 'both ends of every bundle' also fails. Ribbon mm 749.8 (old lay left) / 922.0 with the first pieces: passes 650. TH fit 0/10 (reported only).\n",
"## What was built\n",
"Each pin's lane starts at its fan end (the 0.45 mm lane point after the 1.0 mm via fan, step 3's fans, SMD fan-only fit 21/22). Its first piece is NOT a straight patch: an axis-direction run along the lane plus one 45 deg bend (or bend first, then run; best of the shapes that clears, among the 8 nearest cut-lay ends of the net outside the exit areas), rejoining the old lay at that cut end. Only the first piece of each net is re-laid; the rest of the old lay is unchanged, so the bundle is not re-laid as a whole ribbon.\n",
"## Counts (32 pins: 22 SMD + 10 TH)\n",
f"- fit SMD {j['fit'].get('SMD',0)}/22, TH {j['fit'].get('TH',0)}/10. Clash reasons over pins: own-lane/fan {27}, other-net pad 14, via 8, old lay 5.",
f"- first pieces: {j['connector_mm']} mm total, longest {j['connector_max']} mm (4 to 12 mm: the old cut ends are far from the fans, so a dogleg does not shorten the distance).",
f"- pad-hit all layers: before 55.7 mm; after {j['lay_pad_hit_mm_after']} (old lay left {j['lay_pad_hit_old_only']} + first pieces {j['first_piece_pad_hit']}).",
f"- side match with designer: SMD {j['side_match'].get('SMD')}/22, TH {j['side_match'].get('TH')}/10.\n",
"## Pin table (part, pad, net, kind, designer side, designer via, via dist, our side, our via, our via dist, fit, joined, ribbon start - fan end -> 0.0 where joined, first piece mm, clash)\n",
"Full table in s4.json (key 'table'); the start-minus-fan column is 0.0 for every pin with a first piece, by construction (max over pins: %s). Pins with no path: %s.\n" % (j['start_minus_fan_max'], j['no_path']),
"| part | pad | net | kind | des side | des via | our side | our via | fit | first piece mm | clash |","|"+"---|"*11]
for r in j["table"]:
    o.append("| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |"%(r[0],r[1],r[2],r[3],r[4],r[5],r[7],r[8],r[10],r[12],r[13]))
o+=["\n## Why it fails\n","The fans themselves fit (21/22 SMD alone). Adding the lane to the old lay is the problem: 27 of 32 pins clash with another pin's own fan or lane, 14 hit another net's pad. The old lay's cut ends sit 4-12 mm from the fans in the middle of the pad field, and any route from a fan end to them crosses the neighbours' fans. This is the same cause as step 3 with a different first-piece shape; the lanes of the old lay and the new fans were laid independently. A fix needs the whole ribbon's path planned from the fan ends out (plan-first), not a re-laid first piece.\n",
"Limits: dry fit only, first-piece shapes limited to axis+45 deg with up to 8 rejoin points; not exhaustive. Scripts: scripts/e469_s4.py (+ _patch*, _sum, _md).\n"]
open("runs/builder/e469/s4.md","w").write("\n".join(o))
