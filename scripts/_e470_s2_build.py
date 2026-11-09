s = open("scripts/e470_s1.py").read()
a = s.index("STUBS = (1.5"); b = s.index("# ---- count")
head = s[:a]; tail = s[b:]
head = head.replace('"""E470 s1:', '"""E470 s2 (assembled by scripts/_e470_s2_build.py from e470_s1 head/tail + _e470_s2_mid):').replace("e470_s1.py", "e470_s2.py")
tail = tail.replace("s1.json", "s2.json").replace("s1_table.md", "s2_table.md").replace('"lay.kicad_pcb"', '"lay2.kicad_pcb"').replace("OUT + \"lay.kicad_pcb\"", "OUT + \"lay2.kicad_pcb\"")
tail = tail.replace("summary = dict(", "summary = dict(sides=side_report, ")
open("scripts/e470_s2.py", "w").write(head + open("scripts/_e470_s2_mid.py").read() + tail)
dbg = '''
def _hitpads(q):
    m = q["w"] / 2 + CLR - TOL; res = set()
    for p in pads:
        if p.GetNetCode() == netcode[q["net"]] or not p.IsOnLayer(q["layer"]): continue
        x0, y0, x1, y1 = pbox[id(p)]
        k = max(2, int(math.dist(q["a"], q["b"]) / 0.05))
        for i in range(k + 1):
            t = i / k; x = q["a"][0] + (q["b"][0] - q["a"][0]) * t; y = q["a"][1] + (q["b"][1] - q["a"][1]) * t
            if x0 - m <= x <= x1 + m and y0 - m <= y <= y1 + m: res.add(p.GetParentFootprint().GetReference() + "." + p.GetNumber()); break
    return sorted(res)
json.dump([dict(net=q["net"], pin=(q["pin"] is not None), layer=LN[q["layer"]], a=[round(v, 2) for v in q["a"]], b=[round(v, 2) for v in q["b"]], pads=_hitpads(q)) for i, q in enumerate(pieces) if "pad" in bad_piece[i]], open(OUT + "s2_padhits.json", "w"), indent=0)
'''
s = open("scripts/e470_s2.py").read()
open("scripts/e470_s2.py", "w").write(s + dbg)
