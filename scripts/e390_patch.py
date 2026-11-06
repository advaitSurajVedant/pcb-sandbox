import re
p = "scripts/window_clip.py"
s = open(p).read()
s = s.replace('A, OUT, mm, inside = R3.A, Path("runs/builder/e387"), pcbnew.FromMM, R3.inside',
 'ARM = os.environ.get("E390", "")   # "" = current arm, "obst" = strip copper kept as fixed obstacles\nA, OUT, mm, inside = R3.A, Path("runs/builder/e390/" + (ARM or "cur") if ARM is not None and os.environ.get("E390") is not None else "runs/builder/e387"), pcbnew.FromMM, R3.inside\nPINS = []')
# pads/vias/tracks of non-lifted nets: use outset box C when obst arm
s = s.replace('def clipped_board(lifted, dst, nets, B):\n    """Write the clipped board; returns number of crossing pins."""\n    b = pcbnew.LoadBoard(str(lifted))',
 'def clipped_board(lifted, dst, nets, B):\n    """Write the clipped board; returns number of crossing pins."""\n    C = [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET] if ARM == "obst" else B\n    b = pcbnew.LoadBoard(str(lifted))')
s = s.replace('if not inside(tmm(q.x), tmm(q.y), B):\n                outs.append(pd)', 'if not inside(tmm(q.x), tmm(q.y), C):\n                outs.append(pd)')
s = s.replace('''            if not inside(tmm(p.x), tmm(p.y), B):
                b.RemoveNative(t)
        elif cls == "PCB_ARC":
            if not all(inside(tmm(p.x), tmm(p.y), B) for p in''', '''            if not inside(tmm(p.x), tmm(p.y), C if t.GetNetname() not in nets else B):
                b.RemoveNative(t)
        elif cls == "PCB_ARC":
            if not all(inside(tmm(p.x), tmm(p.y), C if t.GetNetname() not in nets else B) for p in''')
s = s.replace('            c = S.clip(seg, *B)\n', '            c = S.clip(seg, *(C if t.GetNetname() not in nets else B))\n')
s = s.replace('    for i, ((nn, lay, _, _), (x, y, w, net)) in enumerate(pins.items()):', '    PINS[:] = [(x, y) for (x, y, w, net) in pins.values()]\n    for i, ((nn, lay, _, _), (x, y, w, net)) in enumerate(pins.items()):')
# classification
s = s.replace('def key(t):', '''def marks(r):
    out = []
    for v in r.get("violations") or []:
        its = v.get("items") or []
        if its and its[0].get("pos"):
            out.append((v["type"], round(its[0]["pos"]["x"], 1), round(its[0]["pos"]["y"], 1), [(i["pos"]["x"], i["pos"]["y"]) for i in its if i.get("pos")]))
    return out


def classify(dd, bd, B, pins):
    """new marks (type+pos not in base) by place: pin (<0.3 mm of a boundary pin) / box / strip / outside."""
    old = {(t, x, y) for t, x, y, _ in marks(bd)}
    res = {"pin": 0, "box": 0, "strip": 0, "outside": 0}
    for t, x, y, ps in marks(dd):
        if (t, x, y) in old:
            continue
        if any(math.hypot(px - qx, py - qy) < 0.3 for px, py in ps for qx, qy in pins):
            res["pin"] += 1
        elif inside(x, y, B):
            res["box"] += 1
        elif inside(x, y, [B[0] - OUTSET, B[1] - OUTSET, B[2] + OUTSET, B[3] + OUTSET]):
            res["strip"] += 1
        else:
            res["outside"] += 1
    return res


def key(t):''',1)
s = s.replace('            row["new_drc"] = F.vdelta(F.vkeys(dd), bk)', '            row["new_drc"] = F.vdelta(F.vkeys(dd), bk)\n            row["where"] = classify(dd, bd, B, list(PINS))')
open(p, "w").write(s)
