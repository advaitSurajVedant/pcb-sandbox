p = "router/fr_keepout/e340_replay_lay.py"
s = open(p).read()
a = "    uw = list(C.uw)\n"
assert s.count(a) == 1
b = a + """    RES = _os.environ.get("E360_RESERVE") == "1"
    E360S = dict(legs=0, blocks=0, retries=0, retry_ok=0, last_rm=False)
    DONE_K = set()
    LANES = {}
    if RES:   # E360: outer edge inward; the straight pin-to-pin lanes of the wires not yet laid are kept free for each search
        from router.fr_keepout import e360_reserve as _e360
        _nx, _ny = -C.uy, C.ux
        _srt = sorted(range(len(uw)), key=lambda i_: (uw[i_][0][0] - C.cn[0]) * _nx + (uw[i_][0][1] - C.cn[1]) * _ny)
        uw = [uw[i_] for i_ in _e360.outer_in(_srt)]
        for j_, (ne_, fe_, p_, q_) in enumerate(uw):
            P_ = (C.tomm(p_.GetPosition().x), C.tomm(p_.GetPosition().y))
            Q_ = (C.tomm(q_.GetPosition().x), C.tomm(q_.GetPosition().y))
            ent_ = DT.get(p_.GetNetname(), {})
            sg_ = [x_ for x_ in ent_.get("seg", []) if x_[4] in (C.F_Cu, C.B_Cu)]
            dp_ = designer_path(sg_, ent_.get("via", []), P_, Q_) if sg_ else None
            ls_ = {L_ for _, L_ in dp_[0]} if dp_ else {C.F_Cu, C.B_Cu}
            cells_ = _e360.lane_cells(P_, Q_, G, C.ridx)
            LANES[j_] = {L_: cells_ for L_ in ls_}
"""
s = s.replace(a, b, 1)
a2 = "        CUR_NET[0] = net\n        LEGK[0] = k\n"
assert s.count(a2) == 1
s = s.replace(a2, a2 + "        DONE_K.update(range(k))\n", 1)
a3 = "    return dict(uw=uw, wires=wires, fol_mm=0.0, tot_mm=tot, kind=\"e340\" + arm, allfails=fails, net_fail=nfail)"
assert s.count(a3) == 1
s = s.replace(a3, "    if RES:\n        E360S.pop('last_rm', None); E360S['wires_laid'] = len(wires); E360S['wires'] = len(uw)\n" + a3[:-1] + ", e360=E360S if RES else None)", 1)
open(p, "w").write(s)
