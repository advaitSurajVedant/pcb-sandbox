from pathlib import Path
p = Path("router/fr_keepout/ribbon_lay.py")
s = p.read_text()
s = s.replace('src, dst = sys.argv[1], sys.argv[2]\n', 'src, dst = sys.argv[1], sys.argv[2]\nFORCED = len(sys.argv) > 3 and sys.argv[3] == "forced"  # E276: legal exit pitch, staggered ends, stand-in pad list\nEXIT_L = 2.0\n')
# widths: in forced mode don't shrink to gap, exit pitch instead
s = s.replace('        w = min(w, gap - clr - 0.02)\n        if w < 0.1:',
              '        if not FORCED:\n            w = min(w, gap - clr - 0.02)\n        if w < 0.1:')
old = s[s.index("    # lay at the narrow pitch"):s.index("    stats[\"laid\"] += 1")]
new = '''    if FORCED:
        wmax = max(w_[2] for w_ in wires0)
        pe = max(gap, wmax + max(w_[3] for w_ in wires0) + 0.02)    # exit pitch: legal wire + clearance
        sc = pe / gap
        eoff = [o * sc for o in off]
        fanf = max(0.0, (span_w - (max(eoff) - min(eoff))) / 2)
        # stagger: on each side of the centre the outermost wire ends first, each next one a pitch further
        order = {}
        for sgn in (1, -1):
            side = sorted([i for i, o in enumerate(eoff) if (o >= 0) == (sgn > 0)], key=lambda i: -abs(eoff[i]))
            for r, i in enumerate(side):
                order[i] = r
        extra = max(order.values()) * pe
        run0 = D - fanf - extra
        if run0 < EXIT_L + 1.0:
            run0 = D - extra - 0.5
        if run0 < EXIT_L + 1.0:
            drop("run_short")
            continue
        tracks_now = list(board.GetTracks()) + [t for t, _ in new]
        placed = None
        for k in [0] + [s_ * j for j in range(1, int(span_n / 0.1) + 1) for s_ in (1, -1)]:
            cand, bad = [], False
            for i, (x, y, w, clr, nc_, lay, net) in enumerate(wires0):
                ax, ay = x + ux * EXIT_L + vx * (eoff[i] - off[i] + k * 0.1), y + uy * EXIT_L + vy * (eoff[i] - off[i] + k * 0.1)
                L = run0 + order[i] * pe
                bx, by = x + ux * L + vx * (eoff[i] - off[i] + k * 0.1), y + uy * L + vy * (eoff[i] - off[i] + k * 0.1)
                segs = [(x, y, ax, ay, w, clr, nc_), (ax, ay, bx, by, w, clr, nc_)]
                if any(blocked(sg, lay, tracks_now) for sg in segs):
                    bad = True
                    break
                cand.append((segs, lay, net, (bx, by, w, i)))
            if not bad:
                placed = cand
                break
        if not placed:
            drop("blocked")
            stats.setdefault("dbg", []).append(DBG[:1])
            continue
        for (segs, lay, net, (bx, by, w, i)) in placed:
            for wire in segs:
                t = pcbnew.PCB_TRACK(board)
                t.SetStart(pcbnew.VECTOR2I(mm(wire[0]), mm(wire[1])))
                t.SetEnd(pcbnew.VECTOR2I(mm(wire[2]), mm(wire[3])))
                t.SetWidth(mm(wire[4]))
                t.SetLayer(lay)
                t.SetNet(net)
                board.Add(t)
                new.append((t, net))
            fp = P[i].GetParentFootprint()
            stats.setdefault("standins", []).append(dict(net=P[i].GetNetname(), pin=fp.GetReference() + "-" + P[i].GetNumber(),
                                                         x=bx, y=by, w=w, layer="F.Cu" if lay == pcbnew.F_Cu else "B.Cu"))
        stats["laid"] += 1
        stats["wires"] += len(placed)
        stats["ribbon_mm"] += sum(run0 + order[i] * pe for i in range(len(placed)))
        stats.setdefault("nets", []).extend(nets)
        continue
''' 
s = s.replace(old, new + old[0:0])
# the non-forced path must stay: re-append old block after 'continue'
s = s.replace(new, new + old)
p.write_text(s)
