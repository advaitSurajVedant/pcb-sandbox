exec(open("scripts/e562_s1.py").read().split("rows = []")[0])
d = json.load(open(ROOT / "runs/autopsy/fr-keepout@v72-e14-t1/dev-v2-rs2/pcbench__Aleste-520EX_aleste.json"))
b = A.parse_board(ROOT / d["routed"]); clr = d["rules"]["clearance"]
for o in d["list"]:
    if o["net"] not in ("/Periphery/KM13", "/Gate Array/MAP16") or o["class"] != "via": continue
    a, c = o["a"], o["b"]; net = o["net"]
    x0 = min(a[0], c[0]) - 10; y0 = min(a[1], c[1]) - 10
    W = int((abs(a[0]-c[0]) + 20)/RES); H = int((abs(a[1]-c[1]) + 20)/RES)
    for L in (0, 1):
        g = raster(b, net, L, x0, y0, W, H, clr + 0.2)
        for p in (a, c):
            i, j = int((p[0]-x0)/RES), int((p[1]-y0)/RES)
            print(net, L, p, "blocked frac in 9x9:", g[j-4:j+5, i-4:i+5].mean().round(2))
        print("free frac", 1 - g.mean())
    sp = [(round(a[0]+dx), round(a[1]+dy)) for dx in range(-8, 9) for dy in range(-8, 9)]
    sp = [s for s in sp if E.room(b, s[0], s[1], net, d["rules"]["via"], clr)[0]]
    lab = []
    for L in (0, 1):
        g = raster(b, net, L, x0, y0, W, H, clr + 0.2)
        for p in (a, c):
            i, j = int((p[0]-x0)/RES), int((p[1]-y0)/RES); g[j-4:j+5, i-4:i+5] = False
        lab.append(ndi.label(~g)[0])
    at = lambda l, p: l[int((p[1]-y0)/RES), int((p[0]-x0)/RES)]
    for L in (0, 1):
        print(net, "L", L, "spots", len(sp), "reach a", sum(1 for s in sp if at(lab[L], s) and at(lab[L], s) == at(lab[L], a)), "reach c", sum(1 for s in sp if at(lab[L], s) and at(lab[L], s) == at(lab[L], c)), "a-c same", at(lab[L], a) == at(lab[L], c))
