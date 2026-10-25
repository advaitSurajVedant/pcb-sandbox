import re
p = "router/e077_ceiling.py"
s = open(p).read()

helper = '''
FO_ZONE_MM = 3.0  # E106: fan-out zone without a via = this far along the copper from the pad


def fan_split(designer, nets):
    """E106. For each bus net in `nets`: split the designer's copper into the fan-out zone of each pad (from the pad
    along its copper to the first via; FO_ZONE_MM along it when no via is met) and the rest. Returns (fo, tr, stats):
    lists of unattached copies of tracks/vias; a track cut by the 3 mm limit is cut in two (zone part, rest)."""
    import pcbnew
    fo, tr = [], []
    st = dict(pads=0, pads_no_via=0)
    by_net = defaultdict(list)
    for t in designer.GetTracks():
        if t.GetNetname() in nets:
            by_net[t.GetNetname()].append(t)
    pads = defaultdict(list)
    for f in designer.GetFootprints():
        for pd in f.Pads():
            if pd.GetNetname() in nets:
                pads[pd.GetNetname()].append(pd)

    def key(pt):
        return (round(pt.x / 1e4), round(pt.y / 1e4))  # 10 um buckets
    for n in nets:
        items = by_net[n]
        trk = [t for t in items if t.GetClass() != "PCB_VIA"]
        vias = {key(v.GetPosition()): v for v in items if t.GetClass() == "PCB_VIA" for v in [v]
                if v.GetClass() == "PCB_VIA"}
        at = defaultdict(list)  # node -> [(track index, other end point, other key)]
        for i, t in enumerate(trk):
            at[key(t.GetStart())].append(i)
            at[key(t.GetEnd())].append(i)
        zone = {}  # track index -> (start point of the covered part, covered mm from the start) or "all"
        zvia = set()
        for pd in pads[n]:
            st["pads"] += 1
            roots = [i for i, t in enumerate(trk) if t.GetLayer() in pd.GetLayerSet().Seq() and
                     (pd.HitTest(t.GetStart()) or pd.HitTest(t.GetEnd()))]
            # unlimited walk to vias
            seen, order, found = {}, [], False
            stack = []
            for i in roots:
                t = trk[i]
                a = t.GetStart() if pd.HitTest(t.GetStart()) else t.GetEnd()
                stack.append((i, key(a), 0.0))
            while stack:
                i, k0, d0 = stack.pop()
                if i in seen:
                    continue
                t = trk[i]
                ks, ke = key(t.GetStart()), key(t.GetEnd())
                k1 = ke if k0 == ks else ks
                seen[i] = (k0, d0)
                order.append(i)
                L = t.GetLength() / NM
                if k1 in vias:
                    found = True
                    zvia.add(k1)
                    continue
                for j in at[k1]:
                    stack.append((j, k1, d0 + L))
            if found:
                for i in order:
                    zone[i] = "all"
            else:
                st["pads_no_via"] += 1
                for i in order:
                    k0, d0 = seen[i]
                    cover = FO_ZONE_MM - d0
                    if cover <= 0 or zone.get(i) == "all":
                        continue
                    zone[i] = (k0, min(cover, trk[i].GetLength() / NM), zone.get(i))
        for i, t in enumerate(trk):
            z = zone.get(i)
            if z is None:
                tr.append(t.Duplicate())
            elif z == "all":
                fo.append(t.Duplicate())
            else:
                k0, cover, _ = z
                L = t.GetLength() / NM
                if cover >= L - 1e-6 or t.GetClass() == "PCB_ARC":
                    fo.append(t.Duplicate())
                    continue
                s_, e_ = t.GetStart(), t.GetEnd()
                a, b_ = (s_, e_) if key(s_) == k0 else (e_, s_)
                f = cover / L
                m = pcbnew.VECTOR2I(int(a.x + (b_.x - a.x) * f), int(a.y + (b_.y - a.y) * f))
                c1, c2 = t.Duplicate(), t.Duplicate()
                c1.SetStart(a); c1.SetEnd(m)
                c2.SetStart(m); c2.SetEnd(b_)
                fo.append(c1)
                tr.append(c2)
        for k, v in vias.items():
            (fo if k in zvia else tr).append(v.Duplicate())
    return fo, tr, st

'''
s = s.replace("\ndef prep_arms(", helper + "\ndef prep_arms(", 1)

# in prep_arms: arms 7 / 8
old = "        netcodes = {n: b.GetNetcodeFromNetname(n) for n in keep[k]}\n"
new = '''        if k in (7, 8):  # E106: FO keeps the fan-out zones of the bus nets, TR keeps the rest of their copper
            fo, tr, st7 = fan_split(designer, bus)
            sel = fo if k == 7 else tr
            kept_len, kept_vias, kept_segs, kept_nets = 0.0, 0, 0, set()
            for c in sel:
                c.SetNetCode(b.GetNetcodeFromNetname(c.GetNetname()))
                b.Add(c)
                kept_nets.add(c.GetNetname())
                if c.GetClass() == "PCB_VIA":
                    kept_vias += 1
                else:
                    kept_segs += 1
                    kept_len += c.GetLength() / NM
            b.Save(str(d / "input.kicad_pcb"))
            for ext in (".kicad_pro", ".kicad_dru"):
                r = src.parent / ("input" + ext)
                if r.is_file():
                    shutil.copyfile(r, d / ("input" + ext))
            info[f"arm{k}"] = dict(kept_share=round(kept_len / total, 3), kept_nets=len(kept_nets),
                                   kept_segments=kept_segs, kept_vias=kept_vias, **st7)
            continue
''' 
assert old in s
s = s.replace(old, new + old, 1)
s = s.replace("    keep = {0: set(), 1: bus, 2: all_nets - set(open_nets or [])}",
              "    keep = {0: set(), 1: bus, 2: all_nets - set(open_nets or []), 7: bus, 8: bus}")

# run_board: arms 7/8
old2 = "    if skip_route:\n        info2 = prep_sub(row, wd, [2], open0)\n"
new2 = '''    for k7 in (7, 8):  # E106 arms FO (7) and TR (8): designer bus copper in / outside the pad fan-out zones
        if k7 not in ARMS:
            continue
        i7 = prep_sub(row, wd, [k7], [])[f"arm{k7}"]
        d7 = wd / f"arm{k7}"
        if skip_route:  # dry: DRC of the kept copper alone = clashes with our rules
            try:
                for ext in (".kicad_pro", ".kicad_dru"):
                    if (d7 / ("input" + ext)).is_file():
                        shutil.copyfile(d7 / ("input" + ext), d7 / ("probe" + ext))
                shutil.copyfile(d7 / "input.kicad_pcb", d7 / "probe.kicad_pcb")
                c, _ = drc(d7 / "probe.kicad_pcb", d7 / "drc_dry.json")
                i7.update(clash=c.get("clearance", 0), dry_shorts=c.get("shorting_items", 0))
            except Exception as e:  # noqa: BLE001
                i7["drc_error"] = repr(e)[:200]
            rows.append(dict(board=row["board"], arm=("FO" if k7 == 7 else "TR"), dry=True,
                             bus_nets=info["bus_nets"], **i7))
        else:
            secs, rc = route(d7, budget)
            rows.append(measure(row, "FO" if k7 == 7 else "TR", d7, secs, rc, dict(base, **i7)))
    if skip_route and (7 in ARMS or 8 in ARMS) and 1 not in ARMS:
        return rows
'''
assert old2 in s
s = s.replace(old2, new2 + old2, 1)
s = s.replace('for k in (0, 1, 2, 3, "3L", "3O"):', 'for k in (0, 1, 2, 3, "3L", "3O", "FO", "TR"):')
open(p, "w").write(s)

# launcher
p = "router/e100_launch.py"
s = open(p).read()
s = s.replace('"run3os": "6"}', '"run3os": "6", "dry106": "7,8", "run106": "7,8"}')
s = s.replace('("e104" if "3os" in mode else "e100")', '("e106" if "106" in mode else "e104" if "3os" in mode else "e100")')
s = s.replace("usage: e100_launch.py dry|run|dry3os|run3os", "usage: e100_launch.py dry|run|dry3os|run3os|dry106|run106\nE106: dry106 / run106 = arms FO (7) and TR (8): the designer's bus copper in / outside the pad fan-out zones.")
open(p, "w").write(s)
