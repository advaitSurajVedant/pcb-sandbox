f = "router/fr_keepout/lane_ribbon_lay.py"
s = open(f).read()


def rep(a, b, cnt=1):
    global s
    assert s.count(a) == cnt, (a, s.count(a))
    s = s.replace(a, b)


rep("MAX_POPS = 400000\n", '''MAX_POPS = 400000
E340_ARM = __import__("os").environ.get("E340_ARM", "")   # E340: "" = as before | R = designer wires as proposals | F = designer within 3 mm of the pins
E340_LOG = E340_ARM != "" or __import__("os").environ.get("E340_LOG", "") == "1"   # log every failed exact check: kind, pad overlap depth, distance to the pin rows
STOPS = []
GRP = [None]


def _stop(kind, pts=None, box=None):
    if not E340_LOG:
        return
    d = dict(kind=kind)
    if box is not None:
        l_, r_, t_, b_ = box
        q = pts[(pts[:, 0] > l_) & (pts[:, 0] < r_) & (pts[:, 1] > t_) & (pts[:, 1] < b_)]
        if len(q):
            dep = np.minimum.reduce([q[:, 0] - l_, r_ - q[:, 0], q[:, 1] - t_, b_ - q[:, 1]])
            kk = int(dep.argmax()); d["depth"] = float(dep[kk])
            if GRP[0] is not None and len(GRP[0]):
                d["dist"] = float(np.hypot(GRP[0][:, 0] - q[kk, 0], GRP[0][:, 1] - q[kk, 1]).min())
    STOPS.append(d)
''')
rep("DBG.append('lane-lane'); return False", "DBG.append('lane-lane'); _stop('lane'); return False")
rep("DBG.append('acc'); return False", "DBG.append('acc'); _stop('acc'); return False")
rep("DBG.append('pad2 ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); return False",
    "DBG.append('pad2 ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); _stop('pad', Sk, (l_, r_, t_, b2)); return False")
rep("DBG.append('pad ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); return False",
    "DBG.append('pad ' + pd.GetParentFootprint().GetReference() + pd.GetNumber()); _stop('pad', allp, (l_, r_, t_, b2)); return False")
rep('if ORA or _E.get("E338_REPLAY", ""):\n        db_', 'if ORA or _E.get("E338_REPLAY", "") or E340_ARM:\n        db_')
rep("        fparts = {pad_at(*e).GetParentFootprint().GetReference() for e in far}\n",
    "        fparts = {pad_at(*e).GetParentFootprint().GetReference() for e in far}\n"
    "        GRP[0] = np.array([[tomm(p_.GetPosition().x), tomm(p_.GetPosition().y)] for p_ in allpads if p_.GetParentFootprint().GetReference() in ({S} | fparts)])\n")
rep('if _E.get("E338_LAY", "") == "W":', 'if _E.get("E338_LAY", "") == "W" or E340_ARM:')
rep("            res = _wl.lay_group(CW)\n", '''            if E340_ARM:
                from router.fr_keepout import e340_replay_lay as _e340
                res = _e340.lay_group(CW, DT, E340_ARM)
            else:
                res = _wl.lay_group(CW)
''')
rep("    print(json.dumps(dict(dbg_counts=dict(cnt_),", '''    e340 = None
    if E340_LOG:
        pads_ = [x for x in STOPS if x["kind"] == "pad"]
        e340 = dict(stops=len(STOPS), by_kind=dict(_c.Counter(x["kind"] for x in STOPS)), pad=len(pads_),
                    pad_near=sum(1 for x in pads_ if x.get("dist", 1e9) <= 3.0), pad_shallow=sum(1 for x in pads_ if x.get("depth", 1e9) < G),
                    pad_both=sum(1 for x in pads_ if x.get("dist", 1e9) <= 3.0 and x.get("depth", 1e9) < G))
    print(json.dumps(dict(e340=e340, dbg_counts=dict(cnt_),''')
open(f, "w").write(s)
