p = 'scripts/section_score.py'
s = open(p).read()
s = s.replace('''        r = {"vias": nv, "wire_mm": round(wire, 1), "sbs_mm": round(sbs, 1), "gap_n": int(len(g))}
''', '''        r = {"vias": nv, "wire_mm": round(wire, 1), "sbs_mm": round(sbs, 1), "gap_n": int(len(g))}
        r["nets"] = len(byn)
        lw = {}
        for c in cl:
            lw[int(c[5])] = lw.get(int(c[5]), 0.0) + math.hypot(c[2] - c[0], c[3] - c[1])
        tot = sum(lw.values()) or 1.0
        r["lay_share"] = [round(lw.get(k, 0.0) / tot, 3) for k in (0, 1)]
        r["pads"] = sum(1 for q in self.b["pads"] if x0 <= q[0] <= x1 and y0 <= q[1] <= y1)
        r["pin_row"] = sum(1 for q in self.pinends if x0 <= q[0] <= x1 and y0 <= q[1] <= y1)
''')
s = s.replace('''        self.names = b["nets"]
''', '''        self.names = b["nets"]
        self.pinends = []
''', 1)
s = s.replace('''    so, sd = Side(b, clear), Side(d, clear)
''', '''    so, sd = Side(b, clear), Side(d, clear)
    so.pinends = [p for bd in found for p in bd["ends_a"] + bd["ends_b"]]
''')
s = s.replace('''    ap.add_argument("--out",''', '''    ap.add_argument("--dump-all", default="", help="write one row per active 10 mm window of every board to this jsonl")
    ap.add_argument("--out",''')
s = s.replace('''        allr.append(r)
''', '''        allr.append(r)
        if a.dump_all:
            with open(a.dump_all, "a") as fh:
                for w in r["sizes"]["10"]["all"]:
                    if w["active"]:
                        fh.write(json.dumps({"board": n, **w}) + "\\n")
''')
open(p, 'w').write(s)
