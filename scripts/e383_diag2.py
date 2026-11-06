import sys, math
sys.path.insert(0, "router/fr_keepout")
import via_row as V
R = "runs/structure-freeze/dev-v2-rs2/"
a = V._autopsy()
for n, b in (("p8000", "pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator"), ("aleste", "pcbench__Aleste-520EX_aleste")):
    inp = R + b + "/input.kicad_pcb"
    bi = a.parse_board(__import__("pathlib").Path(inp))
    buses = a.find_bundles(bi, inp, a.ratsnest(bi, max_pads=5000))
    w, clr, vd, vh = V._rules(inp)
    pads, names = bi["pads"], bi["nets"]
    out = []
    for bus in buses[:12]:
        nn = len(bus["nets"])
        A, B = bus["ends_a"], bus["ends_b"]
        ca = (sum(p[0] for p in A) / nn, sum(p[1] for p in A) / nn)
        cb = (sum(p[0] for p in B) / nn, sum(p[1] for p in B) / nn)
        L = math.hypot(cb[0] - ca[0], cb[1] - ca[1])
        if L < 6:
            continue
        u = ((cb[0] - ca[0]) / L, (cb[1] - ca[1]) / L)
        own = {i for i, x in enumerate(names) if x in set(bus["nets"])}
        pitch = max(w + clr, 0.8)
        hw = (nn - 1) / 2 * pitch + w / 2 + clr
        ns = int((L - 2) / 0.25) + 1
        pts = [(ca[0] + u[0] * (1 + k * .25), ca[1] + u[1] * (1 + k * .25)) for k in range(ns)]
        h1 = sum(V._blocked(pts, pads, 1, hw, own)); h2 = sum(V._blocked(pts, pads, 2, hw, own))
        out.append((nn, round(L, 1), round(hw, 1), ns, h1, h2))
    print(n, "w,clr,vd", w, clr, vd, "(n,L,hw,samples,blockedF,blockedB):", out)
