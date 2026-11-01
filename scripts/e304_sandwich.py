"""E304 step 1: pins of non-lane nets that sit between lane pins of the same part (within 1.5 pin pitch of >=2 lane pins).
usage: /usr/bin/python3 scripts/e304_sandwich.py <input.kicad_pcb> <lanes.json> <out.json>"""
import json, math, sys
import pcbnew

board, lanes_p, out = sys.argv[1:4]
b = pcbnew.LoadBoard(board)
lanes = json.load(open(lanes_p))
lane_nets = {l["net"] for l in lanes}
pads = {}
cnt, byref = {}, {}
for fp in b.GetFootprints():
    for p in fp.Pads():
        c = p.GetPosition()
        ref = "%s-%s" % (fp.GetReference(), p.GetNumber())
        pads[ref] = dict(ref=ref, part=fp.GetReference(), net=p.GetNetname(), x=c.x / 1e6, y=c.y / 1e6)
        cnt[p.GetNetname()] = cnt.get(p.GetNetname(), 0) + 1
lane_pins = {}
for l in lanes:
    for k in ("near", "far"):
        lane_pins.setdefault(pads[l[k]]["part"], {})[l[k]] = l["net"]
d = lambda a, c: math.hypot(a["x"] - c["x"], a["y"] - c["y"])
rows = []
for part, lp in lane_pins.items():
    pts = [pads[r] for r in lp]
    pitch = min([d(a, c) for a in pts for c in pts if a is not c] or [0])
    if pitch <= 0:
        continue
    for p in pads.values():
        if p["part"] != part or p["ref"] in lp or not p["net"]:
            continue
        near = [q for q in pts if d(p, q) <= 1.5 * pitch]
        if len(near) < 2:
            continue
        n = p["net"]
        power = any(s in n.upper() for s in ("GND", "VCC", "VDD", "+5V", "+3V3", "+3.3V", "VBUS", "VSS"))
        why = "power net" if power else ("net has %d pins (bus nets have 2)" % cnt[n] if cnt[n] != 2 else "2-pin net; other end not beside the bus or order broke")
        rows.append(dict(pad=p["ref"], net=n, pins=cnt[n], pitch=round(pitch, 2), lane_nbrs=sorted(q["ref"] for q in near),
                         in_lane_nets=n in lane_nets, why=why))
json.dump(rows, open(out, "w"), indent=1)
print(json.dumps(dict(n=len(rows), a13=[r for r in rows if r["pad"] in ("U1-49", "P11-3")][:2], sig=sum(1 for r in rows if r["why"] != "power net"))))
