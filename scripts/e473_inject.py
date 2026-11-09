pieces, vias, report = [], [], []
_SRCFILE = DES if SRC_ == "designer" else "runs/builder/e472/s2_b/lay.kicad_pcb"
_cb = pcbnew.LoadBoard(_SRCFILE)
_bn = set()
for _b in B:
    for _p in _b["pa"] + _b["pb"]: _bn.add(_p.GetNetname())
_LAYMAP = {pcbnew.F_Cu: FL, pcbnew.B_Cu: BL}
_segs = collections.defaultdict(list); _vs = collections.defaultdict(list); _skipped = collections.Counter()
for t_ in _cb.GetTracks():
    nm_ = t_.GetNetname()
    if nm_ not in _bn: continue
    if t_.GetClass() == "PCB_VIA":
        _vs[nm_].append(dict(pos=(mm(t_.GetPosition().x), mm(t_.GetPosition().y)), net=nm_))
        continue
    ly_ = _LAYMAP.get(t_.GetLayer())
    if ly_ is None: _skipped["inner"] += 1; continue
    s_, e_ = t_.GetStart(), t_.GetEnd()
    _segs[nm_].append(dict(net=nm_, pin=None, layer=ly_, a=(mm(s_.x), mm(s_.y)), b=(mm(e_.x), mm(e_.y)), w=mm(t_.GetWidth()), arc=t_.GetClass() == "PCB_ARC"))
_pinof = {}
for _b in B:
    for _p in _b["pa"] + _b["pb"]: _pinof[(_p.GetParentFootprint().GetReference(), _p.GetNumber())] = _p
FANINFO = []


def _kq(p): return (round(p[0], 2), round(p[1], 2))


def _par_near(q, others):
    """another bundle-net wire on the same layer, parallel (<6 deg), within 1.7*pe of q, overlapping >= 1 mm"""
    dx, dy = q["b"][0] - q["a"][0], q["b"][1] - q["a"][1]; L_ = math.hypot(dx, dy)
    if L_ < 1e-6: return False
    for r in others:
        if r["net"] == q["net"] or r["layer"] != q["layer"]: continue
        ex, ey = r["b"][0] - r["a"][0], r["b"][1] - r["a"][1]; M_ = math.hypot(ex, ey)
        if M_ < 1.0 or abs(dx * ey - dy * ex) / (L_ * M_) > 0.105: continue
        d = max(dseg(r["a"], q["a"], q["b"]), dseg(r["b"], q["a"], q["b"]), 0) if False else min(dseg(r["a"], q["a"], q["b"]), dseg(r["b"], q["a"], q["b"]), dseg(q["a"], r["a"], r["b"]), dseg(q["b"], r["a"], r["b"]))
        if d <= 1.7 * pe: return True
    return False


_allseg = [s for v in _segs.values() for s in v]
_lanes_all = []
_pin_seen = set()
for _bi, _b in enumerate(B):
    info = dict(bundle=_b["key"], n=_b["n"], laid=True, direct=False, end_a="ok", end_b="ok", layer="", ribbon_mm=0, vias=0, pins=[])
    for i in range(_b["n"]):
        nm_ = _b["pa"][i].GetNetname()
        info["pins"].append(dict(net=nm_, a=(_b["pa"][i].GetParentFootprint().GetReference(), _b["pa"][i].GetNumber()), b=(_b["pb"][i].GetParentFootprint().GetReference(), _b["pb"][i].GetNumber())))
    report.append(info)
# chain walk per (net, pin)
_taken = set()
for nm_, ss in _segs.items():
    pins_ = [p for p in _pinof.values() if p.GetNetname() == nm_]
    for p in pins_:
        pc = pcen(p); x0, y0, x1, y1 = pbox[id(p)]
        lays_ = [l for l in (FL, BL) if p.IsOnLayer(l)]
        cur = None; chain = []; visited = set()
        cand = [k for k, s in enumerate(ss) if id(s) not in _taken and s["layer"] in lays_ and any(x0 - 0.05 <= q[0] <= x1 + 0.05 and y0 - 0.05 <= q[1] <= y1 + 0.05 for q in (s["a"], s["b"]))]
        if not cand: continue
        # start with the candidate whose far end is farthest from the pad (the leaving wire)
        k0 = cand[0]
        node = pc; fan_vias = []
        stubs = []
        while True:
            # orient the segment so that a is at the node side
            s = ss[k0]; _taken.add(id(s))
            if not (x0 - 0.05 <= s["a"][0] <= x1 + 0.05 and y0 - 0.05 <= s["a"][1] <= y1 + 0.05) and not chain: s["a"], s["b"] = s["b"], s["a"]
            elif chain and math.dist(s["a"], chain[-1]["b"]) > math.dist(s["b"], chain[-1]["b"]): s["a"], s["b"] = s["b"], s["a"]
            chain.append(s)
            if _par_near(s, _allseg) and math.dist(s["a"], s["b"]) >= 1.0: break
            end = s["b"]
            nxt = [k for k, t in enumerate(ss) if id(t) not in _taken and (math.dist(t["a"], end) < 0.06 or math.dist(t["b"], end) < 0.06)]
            vv = [v for v in _vs[nm_] if math.dist(v["pos"], end) < 0.06]
            if vv:
                fan_vias += vv
                nxt = [k for k, t in enumerate(ss) if id(t) not in _taken and t["layer"] != s["layer"] and (math.dist(t["a"], end) < 0.06 or math.dist(t["b"], end) < 0.06)]
            if len(nxt) != 1: break
            k0 = nxt[0]
            if len(chain) > 12: break
        for s in chain: s["pin"] = p
        for v in fan_vias: v["pin"] = p
        # fan shape
        first = chain[0]; st = 0.0; d0 = None
        for s in chain:
            dx, dy = s["b"][0] - s["a"][0], s["b"][1] - s["a"][1]
            if d0 is None: d0 = (dx, dy); st = math.hypot(dx, dy); continue
            if abs(dx * d0[1] - dy * d0[0]) / (math.hypot(dx, dy) * math.hypot(*d0) + 1e-12) < 0.02 and dx * d0[0] + dy * d0[1] > 0: st += math.hypot(dx, dy)
            else: break
        FANINFO.append(dict(pin="%s.%s" % (p.GetParentFootprint().GetReference(), p.GetNumber()), ref=p.GetParentFootprint().GetReference(), net=nm_, stub=round(st, 2),
                            depth=round(math.dist(pc, chain[-1]["b"]), 2), nseg=len(chain), layers=sorted({LN[s["layer"]] for s in chain}), vias=len(fan_vias),
                            lane_layer=None))
# leftover vias without pin: attach to nearest pin of the net so the tail can index them
for nm_, vl in _vs.items():
    pins_ = [p for p in _pinof.values() if p.GetNetname() == nm_]
    for v in vl:
        if v.get("pin") is None and pins_:
            v["pin"] = min(pins_, key=lambda p: math.dist(pcen(p), v["pos"]))
            v["lane"] = True
vias += [v for vl in _vs.values() for v in vl]
pieces += [s for ss in _segs.values() for s in ss]
# lane layer per pin's net
_lay_mm = collections.defaultdict(lambda: collections.Counter())
for q in pieces:
    if q["pin"] is None: _lay_mm[q["net"]][LN[q["layer"]]] += math.dist(q["a"], q["b"])
for f in FANINFO:
    c = _lay_mm.get(f["net"]); f["lane_layer"] = c.most_common(1)[0][0] if c else None
json.dump(dict(fans=FANINFO, skipped=dict(_skipped), arcs=sum(1 for q in pieces if q.get("arc")), n_pieces=len(pieces), n_vias=len(vias), unchained_pins=[
    "%s.%s" % (p.GetParentFootprint().GetReference(), p.GetNumber()) for p in _pinof.values() if not any(f["pin"] == "%s.%s" % (p.GetParentFootprint().GetReference(), p.GetNumber()) for f in FANINFO)]), open(OUT + "fans.json", "w"), indent=1)
