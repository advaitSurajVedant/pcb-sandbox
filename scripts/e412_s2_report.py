import json
L = ["# E412 s2: box arms on the E411 board (informational)", ""]
L.append("E411 treatment: the three nets were not lifted whole. The square cut (cut_nets, box = square + 2 mm) removed only copper inside the box "
         "and kept the rest of each net (Nunchuk w1: +BATT 46 -> 40 tracks, NRF_CSN 16 -> 16, NRF_SCK 15 -> 13; outside stubs kept). "
         "Joining to the kept stubs is the question the pads already pose: the open connections are pad-to-pad per the autopsy list.")
L.append("")
L.append("Base for both arms: runs/builder/e411/w<k>_out.kicad_pcb (E411 best result), other copper kept, same grid + hole-to-hole + edge via rules. "
         "A = E411 box. B = whole-board box. C = whole-board box and A* expansion cap 400000 lifted. Script scripts/e412_boxarms.py, data s2_w<k>.json.")
L.append("")
L.append("| sq | net | connection | A laid | B laid | C laid | len/vias (if laid) | start cells | goal cells | C: goal reachable | C: cells reached |")
L.append("|---|---|---|---|---|---|---|---|---|---|---|")
tot = {"A": 0, "B": 0, "C": 0}
fr = []
for i in (0, 1, 2):
    d = json.load(open("runs/builder/e412/s2_w%d.json" % i))
    A, B, C = (d["arms"][k] for k in "ABC")
    for a, b, c in zip(A, B, C):
        for k, r in zip("ABC", (a, b, c)):
            tot[k] += r["found"]
        f = c.get("frontier", {})
        lv = "" if not c["found"] else "%s/%s" % (c.get("len"), c.get("vias"))
        L.append("| w%d | %s | (%.2f,%.2f)->(%.2f,%.2f) | %s | %s | %s | %s | %s | %s | %s | %s |" % (
            i, a["net"], *a["a"][:2], *a["b"][:2], a["found"], b["found"], c["found"], lv, f.get("start_cells", ""), f.get("goal_cells", ""),
            f.get("goal_reached", ""), f.get("reached_cells", "")))
        if f:
            fr.append((i, a["net"], f["border_top3_by_layer"]))
L.append("")
L.append("Laid: A %d/9, B %d/9, C %d/9." % (tot["A"], tot["B"], tot["C"]))
L.append("")
L.append("## Frontier of the stopped search (arm C; kept nets bordering the reachable region, top 3 by border cells; layer 0 = F, 1 = B; -1 = fixed obstacle with no net: board edge, holes, keepout)")
for i, n, t in fr:
    L.append("- w%d %s: F %s | B %s" % (i, n, t["0"], t["1"]))
L.append("")
L.append("## Reading")
L.append("- The box is not the bound: widening to the whole board (and lifting the 400k expansion cap) lays 0 of 9, same as the E411 box. The reachable region is closed (4-connected flood agrees with the A*: goal not reached).")
L.append("- Border of the closed region: mostly -1 (cells blocked by no net: board edge clearance, drill holes, the hole-to-hole and edge via rules, pad keepouts), then VCC and GND copper, with CHUK_P_GND/CHUK_P1_C on layer B for NRF_CSN/SCK on w1. Kept copper of other nets is only the second reason; the largest part is net-less obstacles.")
L.append("- This differs from s1 (empty board: all 8 lay). So kept copper is part of the wall (VCC, GND mainly), and the net-less obstacles may be pad clearance cells that do not move when copper is lifted. Not tested here: which -1 cells are pad inflation vs edge vs holes.")
L.append("- Caveat: an earlier version of the flood leaked through walls and a first whole-board box ran outside the grid; both fixed before these numbers.")
open("runs/builder/e412/s2.md", "w").write("\n".join(L) + "\n")
json.dump({"laid": tot, "frontier": fr}, open("runs/builder/e412/s2.json", "w"), indent=1)
print(tot)
