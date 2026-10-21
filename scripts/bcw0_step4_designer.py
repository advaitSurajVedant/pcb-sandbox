"""Run with /usr/bin/python3 (pcbnew). How the designer joined each open: zone of the net over both ends, or tracks/vias."""
import json
import pcbnew

R = "runs/builder/pcb-bcw0/"
opens = json.load(open(R + "step4_opens.json"))
MM = 1000000
out = {}
for b, rows in opens.items():
    brd = pcbnew.LoadBoard("runs/fixtures/" + b + "/raw.kicad_pcb")
    zs = list(brd.Zones())
    res = []
    for r in rows:
        join = {"zones": [], "tracks_near_ends": 0, "vias_near_ends": 0}
        for end in (r["a"], r["b"]):
            pt = pcbnew.VECTOR2I(int(end[0] * MM), int(end[1] * MM))
            for z in zs:
                if z.GetNetname() == r["net"]:
                    for lid in z.GetLayerSet().Seq():
                        if z.HitTestFilledArea(lid, pt):
                            nm = brd.GetLayerName(lid)
                            if nm not in join["zones"]:
                                join["zones"].append(nm)
            for t in brd.GetTracks():
                if t.GetNetname() == r["net"] and t.HitTest(pt, int(0.5 * MM)):
                    k = "vias_near_ends" if t.Type() == pcbnew.PCB_VIA_T else "tracks_near_ends"
                    join[k] += 1
        res.append({"net": r["net"], "gap_mm": r["gap_mm"], "designer_join": join})
    out[b] = res
json.dump(out, open(R + "step4_designer.json", "w"), indent=0)
for b, rs in out.items():
    for x in rs:
        print(b[:4], x["net"], x["gap_mm"], x["designer_join"])
