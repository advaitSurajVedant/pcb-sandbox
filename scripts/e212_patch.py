f='router/core/keepcalls.py'; s=open(f).read()
s=s.replace("def feats(c, bd, pa, pb, dom, MM):","def feats(c, bd, pla, plb, dom, MM):")
s=s.replace("any(p is not None and dom and p.pl and p.pl != dom for p in (pa[i], pb[i]))","any(bool(l and dom and l != dom) for l in (pla[i], plb[i]))")
open(f,'w').write(s)
f='router/core/trunk.py'; s=open(f).read()
s=s.replace("import e197_stubs as S  # noqa: E402\n","import e197_stubs as S  # noqa: E402\nimport keepcalls as KC  # noqa: E402\n",1)
old='''def lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm):
    n = bd["wires"]
'''
new='''def lay_bundle(c, ob, bd, accepted, acc, vias_all, grid, prm):
    arm = int(prm.get("arm", 0))
    if arm and bd["plan"] is not None and not bd.get("_armed"):
        # E212 step 3 (default off): keep call per wire, layer-change call per bundle
        n0 = bd["wires"]
        pa0 = [R.find_pad(c, bd["ends_a"][i], bd["nets"][i]) for i in range(n0)]
        pb0 = [R.find_pad(c, bd["ends_b"][i], bd["nets"][i]) for i in range(n0)]
        if not any(p is None for p in pa0 + pb0):
            lc = {}
            for s_ in bd["plan"]["stretches"]:
                lc[s_["layer"]] = lc.get(s_["layer"], 0) + len(s_["cells"])
            dom = max(lc, key=lc.get)
            keep, chg = KC.calls(arm, KC.feats(c, bd, [R.pad_layer(p) for p in pa0], [R.pad_layer(p) for p in pb0], dom, MM))
            ks = [i for i in range(n0) if keep[i]]
            bd2 = dict(bd, _armed=1, wires=len(ks), nets=[bd["nets"][i] for i in ks], ends_a=[bd["ends_a"][i] for i in ks],
                       ends_b=[bd["ends_b"][i] for i in ks])
            p2 = dict(prm, astar=0 if (chg and bd["plan"]["via_rows"]) else prm.get("astar", 1))
            if not ks:
                return [], [], dict(nets=bd["nets"], wires=n0, laid=0, vias=0, len_mm=0.0, trunk_mm=0.0, ends_mm=0.0, fails=[],
                                    why="model: all alone", kept=0, change=chg)
            w_, v_, r_ = lay_bundle(c, ob, bd2, accepted, acc, vias_all, grid, p2)
            r_["wires"], r_["nets"], r_["kept"], r_["change"] = n0, bd["nets"], len(ks), chg
            return w_, v_, r_
    n = bd["wires"]
'''
assert old in s; s=s.replace(old,new,1)
s=s.replace('prm = dict(b=0.3, v=5.0, k=0.0, d=0.0, inner=0.0, shift=0.4)','prm = dict(b=0.3, v=5.0, k=0.0, d=0.0, inner=0.0, shift=0.4, arm=0.0)')
s=s.replace('("--b", "--v", "--k", "--d", "--inner", "--shift")','("--b", "--v", "--k", "--d", "--inner", "--shift", "--arm")')
open(f,'w').write(s)
