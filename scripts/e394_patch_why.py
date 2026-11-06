p = "router/fr_keepout/snap_ends.py"
s = open(p).read()
s = s.replace("""            ok = via_fits(nn, vx, vy)
            for j""", """            ok = via_fits(nn, vx, vy)
            if not ok:
                why["via"] = why.get("via", 0) + 1
            for j""", 1)
s = s.replace("""                        ok = False
                        break
                if ok:
                    for n2, ly2""", """                        ok = False
                        why["pad"] = why.get("pad", 0) + 1
                        break
                if ok:
                    for n2, ly2""", 1)
s = s.replace("""                            ok = False
                            break
            if ok:
                return slay""", """                            ok = False
                            why["wire"] = why.get("wire", 0) + 1
                            break
            if ok:
                return slay""", 1)
s = s.replace("        hw = float(w) / 2\n        for k in range(1, 61):",
              "        hw = float(w) / 2\n        why = fan_why.setdefault((nn, round(x), round(y)), {})\n        for k in range(1, 61):", 1)
s = s.replace("    def fanout(nn,", "    fan_why = {}\n\n    def fanout(nn,", 1)
s = s.replace("    return out, st\n", "    st['fan_why'] = {'%s@%d,%d' % k: v for k, v in fan_why.items()}\n    return out, st\n", 1)
open(p, "w").write(s)
