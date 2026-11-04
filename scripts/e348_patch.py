import re
p='router/fr_keepout/lane_ribbon_lay.py'
s=open(p).read()
s=s.replace("MAX_POPS = 400000\n","MAX_POPS = 400000\nSEARCH_WHY = [\"\"]   # E348: why the last search() returned None\n",1)
a=s.index("def search(obst"); b=s.index("def corners(")
f=s[a:b]
f=f.replace("""    if not (0 <= s[0] < H and 0 <= s[1] < W and 0 <= e[0] < H and 0 <= e[1] < W):
        return None
    if not any(free[d][s] for d in range(8)) or not any(free[d][e] for d in range(8)):
        return None""","""    SEARCH_WHY[0] = "ok"
    if not (0 <= s[0] < H and 0 <= s[1] < W and 0 <= e[0] < H and 0 <= e[1] < W):
        SEARCH_WHY[0] = "outside"; return None
    if not any(free[d][s] for d in range(8)) or not any(free[d][e] for d in range(8)):
        SEARCH_WHY[0] = "end_blocked"; return None""")
f=f.replace("""        if lab[s] == 0 or not (win == lab[s]).any():
            return None""","""        if lab[s] == 0 or not (win == lab[s]).any():
            SEARCH_WHY[0] = "disconnected"; return None""")
f=f.replace("""        if pops > MAX_POPS:   # a search that floods the board without reaching the goal is a failure; stop it
            return None""","""        if pops > MAX_POPS:   # a search that floods the board without reaching the goal is a failure; stop it
            SEARCH_WHY[0] = "max_pops"; return None""")
f=f.replace("""    if goal is None:
        return None""","""    if goal is None:
        SEARCH_WHY[0] = "exhausted"; return None""")
s=s[:a]+f+s[b:]
open(p,'w').write(s)
p='router/fr_keepout/e340_replay_lay.py'
s=open(p).read()
s=s.replace("""        cand = C.search(ob, Ww, (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0), 0.5, fr, lab, gm)
        if not cand:
            return None""","""        cand = C.search(ob, Ww, (ia[0] - i0, ia[1] - j0), (ib[0] - i0, ib[1] - j0), 0.5, fr, lab, gm)
        if _os.environ.get("E348_LOG"):
            import json as _j, sys as _s
            _lr = _s.modules.get("router.fr_keepout.lane_ribbon_lay") or _s.modules.get("lane_ribbon_lay") or _s.modules.get("__main__")
            _why = getattr(_lr, "SEARCH_WHY", [""])[0] if cand is None or not cand else "ok"
            _LEGS.append(dict(net=CUR_NET[0], k=LEGK[0], a=a, b=b, L=int(L), mm=math.hypot(a[0]-b[0], a[1]-b[1]), ok=bool(cand), why=_why if not cand else "ok"))
        if not cand:
            return None""")
s=s.replace("def lay_group(C, DT, arm):","_LEGS = []\nLEGK = [0]\n\n\ndef lay_group(C, DT, arm):",1)
s=s.replace("        net = p.GetNetname()\n        CUR_NET[0] = net\n","        net = p.GetNetname()\n        CUR_NET[0] = net\n        LEGK[0] = k\n",1)
s=s.replace("    return dict(uw=uw, wires=wires,","    if _os.environ.get(\"E348_LOG\"):\n        import json as _j\n        _fo = open(_os.environ[\"E348_LOG\"], \"a\")\n        _fo.write(_j.dumps(dict(kind=\"legs\", legs=_LEGS, nfail=nfail, n_uw=len(uw), n_wires=len(wires))) + \"\\n\"); _fo.close(); _LEGS.clear()\n    return dict(uw=uw, wires=wires,",1)
open(p,'w').write(s)
