pieces, vias, report = [], [], []
t_all = time.time()
ORA = {}
_LM = {"F.Cu": FL, "B.Cu": BL}
for f_ in json.load(open("runs/builder/e474/s1/designer/fans.json"))["fans"]:
    if f_["lane_layer"]: ORA[f_["net"]] = _LM[f_["lane_layer"]]
if MODE == "own":
    ORA = {k: _LM[v] for k, v in json.load(open("runs/builder/e474/s2/own_layers.json")).items()}


def sub_bb(bb, idx):
    s = dict(bb); n = bb["n"]
    for k, v in bb.items():
        if isinstance(v, list) and len(v) == n and k in ("pa", "pb", "pca", "pcb", "nets", "names"): s[k] = [v[i] for i in idx]
    s["n"] = len(idx); return s


def lay_opts(sb, opts, fields):
    tried = []; best = None
    for la, lb in opts:
        res, info = try_option(sb, la, lb, fields); tried.append(info)
        if res and (best is None or res["len"] < best[0]["len"]): best = (res, info)
    return best, tried


order_b = sorted(range(len(B)), key=lambda i: B[i]["D"])
for bi_ in order_b:
    bb = B[bi_]; n = bb["n"]; t0 = time.time()
    direct = bb["D"] < groups[bb["ga"]]["Fmax"] + groups[bb["gb"]]["Fmax"] + 3.0
    if direct:
        for lay in (FL, BL):
            Fa, Fb = gF[(bb["ga"], lay)], gF[(bb["gb"], lay)]
            f_ = min(1.0, max(bb["D"] - 0.5, 0.5) / (Fa + Fb))
            bb.setdefault("Fv", {})[("a", lay)] = Fa * f_; bb["Fv"][("b", lay)] = Fb * f_
    grp = collections.defaultdict(list)
    for i in range(n): grp[ORA.get(bb["names"][i])].append(i)
    info = dict(bundle=bb["key"], n=n, ga=str(bb["ga"]), gb=str(bb["gb"]), laid=True, direct=direct, tried=[], split=len(grp) > 1)
    polys = {}; allps, allvs = [], []; ends_a, ends_b = [], []; lays = {}; mm_ = 0; nlaid = 0
    for lay_, idx in sorted(grp.items(), key=lambda kv: -len(kv[1])):
        sb = sub_bb(bb, idx)
        fields = obstacle_fields(sb, set(sb["names"]))
        opts = [(lay_, lay_)] if lay_ is not None else [(FL, FL), (BL, BL)]
        best, tried = lay_opts(sb, opts, fields)
        if best is None and lay_ is not None:
            best, t2 = lay_opts(sb, [(FL, FL), (BL, BL), (FL, BL), (BL, FL)], fields); tried += t2
        if best is None and lay_ is None:
            best, t2 = lay_opts(sb, [(FL, BL), (BL, FL)], fields); tried += t2
        info["tried"] += tried
        if best is None:
            info["laid"] = False; info.setdefault("unlaid", []).extend(bb["names"][i] for i in idx)
            print(bb["key"], "sub NOT LAID", [bb["names"][i] for i in idx], [t_.get("why") for t_ in tried], flush=True); continue
        res, oi = best
        ps, vs, pl = build_lanes(sb, res)
        for j, i in enumerate(idx): polys[i] = pl[j]; lays[i] = (res["la"], res["lb"])
        allps += ps; allvs += vs; ends_a.append(oi["end_a"]); ends_b.append(oi["end_b"]); mm_ += oi["mm"] * len(idx); nlaid += len(idx)
        laid_pieces += ps; laid_vias += vs
        print(" ", bb["key"], [bb["names"][i] for i in idx], LN[res["la"]], LN[res["lb"]], oi["mm"], oi["end_a"], oi["end_b"], flush=True)
    for i in range(n):
        if i not in polys: polys[i] = [bb["pca"][i], bb["pcb"][i]]; lays[i] = (bb["lay_a"] if "lay_a" in bb else BL,) * 2
    if not nlaid:
        info["note"] = "no ribbon found"; info["laid"] = False; report.append(info); continue
    cnt_a = collections.Counter(l[0] for l in lays.values()); cnt_b = collections.Counter(l[1] for l in lays.values())
    bb["polys"] = polys; bb["lay_a"] = cnt_a.most_common(1)[0][0]; bb["lay_b"] = cnt_b.most_common(1)[0][0]; bb["lay"] = bb["lay_a"]
    bb["pinlay"] = lays
    if direct:
        for lay_ in (FL, BL):
            gF[(bb["ga"], lay_)] = bb["Fv"][("a", lay_)]; gF[(bb["gb"], lay_)] = bb["Fv"][("b", lay_)]
    pieces += allps; vias += allvs
    def _bad(L): return "blocked" if "blocked" in L else (L[0] if L else "ok")
    info.update(layer="/".join(sorted({LN[l[0]] + ("->" + LN[l[1]] if l[0] != l[1] else "") for l in lays.values()})), ribbon_mm=round(mm_ / max(nlaid, 1), 1), vias=len(allvs), tight=None,
                end_a=_bad(ends_a), end_b=_bad(ends_b), t_a=None, t_b=None)
    info["pins"] = [dict(net=bb["names"][i], a=(bb["pa"][i].GetParentFootprint().GetReference(), bb["pa"][i].GetNumber()), b=(bb["pb"][i].GetParentFootprint().GetReference(), bb["pb"][i].GetNumber())) for i in range(n)]
    bb["info"] = info; report.append(info)
    print(info["bundle"], n, info["layer"], "%.0fs" % (time.time() - t0), flush=True)

