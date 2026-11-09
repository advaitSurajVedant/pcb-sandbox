# E474: cut designer copper of each bundle net to the path pad(A) -> pad(B) (drops branches to other parts)
def _kq(p): return (round(p[0], 2), round(p[1], 2))
import heapq as _hq
_keepall = {}
_cutinfo = dict(cut_nets=0, nocut=[], dropped_mm=0.0, dropped_vias=0)
for _b in (B if K_ == "designer" else []):
    for _i in range(_b["n"]):
        _pa, _pb = _b["pa"][_i], _b["pb"][_i]; _nm = _pa.GetNetname()
        _ss = _segs.get(_nm, [])
        if not _ss: continue
        def _near(pt, p):
            x0, y0, x1, y1 = pbox[id(p)]
            return x0 - 0.05 <= pt[0] <= x1 + 0.05 and y0 - 0.05 <= pt[1] <= y1 + 0.05
        _adj = collections.defaultdict(list)
        for _k, _s in enumerate(_ss):
            _adj[_kq(_s["a"])].append((_kq(_s["b"]), _k)); _adj[_kq(_s["b"])].append((_kq(_s["a"]), _k))
        _la = [l for l in (FL, BL) if _pa.IsOnLayer(l)]
        _lb = [l for l in (FL, BL) if _pb.IsOnLayer(l)]
        _src = {_kq(q) for _s in _ss if _s["layer"] in _la for q in (_s["a"], _s["b"]) if _near(q, _pa)}
        _dst = {_kq(q) for _s in _ss if _s["layer"] in _lb for q in (_s["a"], _s["b"]) if _near(q, _pb)}
        _dist = {n: 0.0 for n in _src}; _prev = {}; _h = [(0.0, n) for n in _src]; _hq.heapify(_h); _hit = None
        while _h:
            _d, _n = _hq.heappop(_h)
            if _d > _dist.get(_n, 1e9): continue
            if _n in _dst: _hit = _n; break
            for _m, _k in _adj[_n]:
                _nd = _d + math.dist(_ss[_k]["a"], _ss[_k]["b"])
                if _nd < _dist.get(_m, 1e9):
                    _dist[_m] = _nd; _prev[_m] = (_n, _k); _hq.heappush(_h, (_nd, _m))
        if _hit is None: _cutinfo["nocut"].append(_nm); continue
        _keep = set(); _n = _hit; _nodes = {_hit}
        while _n in _prev:
            _n, _k = _prev[_n]; _keep.add(_k); _nodes.add(_n)
        _K = _keepall.setdefault(_nm, [set(), set()])
        _K[0] |= {id(_ss[_k]) for _k in _keep}; _K[1] |= _nodes
for _nm, (_ids, _nodes) in _keepall.items():
    _ss = _segs[_nm]
    _cutinfo["dropped_mm"] += sum(math.dist(_s["a"], _s["b"]) for _s in _ss if id(_s) not in _ids)
    _segs[_nm] = [_s for _s in _ss if id(_s) in _ids]
    _nv = len(_vs.get(_nm, []))
    _vs[_nm] = [v for v in _vs.get(_nm, []) if _kq(v["pos"]) in _nodes]
    _cutinfo["dropped_vias"] += _nv - len(_vs[_nm]); _cutinfo["cut_nets"] += 1
print("CUT", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in _cutinfo.items() if k != "nocut"}, "nocut", _cutinfo["nocut"], flush=True)
