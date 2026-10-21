"""Run with /usr/bin/python3 (pcbnew). Foreign copper along the straight line of each open (corridor 0.4 mm)."""
import json
import math
import pcbnew

R = "runs/builder/pcb-bcw0/"
opens = json.load(open(R + "step4_opens.json"))
MM = 1000000
out = {}
for b, rows in opens.items():
    brd = pcbnew.LoadBoard(R + "step3/pcbench__" + b + "/routed.kicad_pcb")
    items = []
    for t in brd.GetTracks():
        items.append(("via" if t.Type() == pcbnew.PCB_VIA_T else "track", t))
    for fp in brd.GetFootprints():
        for p in fp.Pads():
            items.append(("pad:" + fp.GetReference() + "." + p.GetNumber(), p))
    res = []
    for r in rows:
        ax, ay = r["a"]
        bx, by = r["b"]
        n = max(2, int(r["gap_mm"] / 0.1))
        blk = {}
        for i in range(n + 1):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            pt = pcbnew.VECTOR2I(int(x * MM), int(y * MM))
            for kind, it in items:
                if it.GetNetname() == r["net"]:
                    continue
                if it.HitTest(pt, int(0.4 * MM)):
                    lay = brd.GetLayerName(it.GetLayer()) if kind in ("track",) else "thru" if kind == "via" else "pad"
                    key = f"{kind} {it.GetNetname()} {lay}"
                    blk[key] = blk.get(key, 0) + 1
        res.append({"net": r["net"], "a": r["a"], "b": r["b"], "gap_mm": r["gap_mm"], "blockers": blk})
    out[b] = res
json.dump(out, open(R + "step4_block.json", "w"), indent=0)
for b, rs in out.items():
    for x in rs:
        print(b[:4], x["net"], x["gap_mm"], x["blockers"])
