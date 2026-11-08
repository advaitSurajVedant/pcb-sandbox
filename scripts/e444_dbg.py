import sys
sys.argv = ["x"]
src = open("scripts/e444_lift.py").read().split("rows = []")[0]
exec(src)
Fn = Fin(str(BASE), str(inp))
inv = {v: n for n, v in Fn.idx.items()}
for o in todo:
    k = Fn.idx.get(o["net"])
    pa = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["a"]); pb = Fn.A._pad_at(Fn.pads_of.get(k, ()), *o["b"])
    wd = round(max(o["width"], MINW), 4); gr = Fn.grid(wd)
    sa, sb = Fn._cells(gr, pa, k), Fn._cells(gr, pb, k)
    out = []
    for p in (o["a"], o["b"]):
        cy, cx = gr.cell(*p)
        out.append([int((gr.full[L][cy-3:cy+4, cx-3:cx+4] == -1).sum()) for L in range(2)])
    print(o["net"], len(sa), len(sb), out, pa[6] if pa else None, pb[6] if pb else None)
