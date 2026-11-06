import re
p='scripts/window_clip.py'
s=open(p).read()
s=s.replace("from router.fr_keepout import keepout, rules  # noqa: E402\n","from router.fr_keepout import keepout, rules  # noqa: E402\nfrom router import copper_normalize as CN  # noqa: E402\n",1)
s=s.replace("    todo = []\n    for fp in b.GetFootprints():\n        outs","    comp = CN.components(b) if E391 else {}\n    todo = []\n    for fp in b.GetFootprints():\n        outs",1)
# pins carry comp
s=s.replace("(x, y, t.GetWidth(), t.GetNet()))","(x, y, t.GetWidth(), t.GetNet(), comp.get(uid, -1), t.GetLayer()))")
s=s.replace("    for t in list(b.GetTracks()):\n        cls = t.GetClass()\n","    for t in list(b.GetTracks()):\n        cls = t.GetClass()\n        uid = t.m_Uuid.AsString()\n",1)
s=s.replace("PINS[:] = [(x, y) for (x, y, w, net) in pins.values()]","PINS[:] = [(x, y) for (x, y, w, net, cp, ly) in pins.values()]\n    groups = {}\n    for (nn, lay, _, _), (x, y, w, net, cp, ly) in pins.items():\n        groups.setdefault((nn, cp), []).append((x, y, lay, w, net))\n    linked = {k: v for k, v in groups.items() if len(v) > 1 and k[1] != -1} if E391 and os.environ.get('E391L', '1') == '1' else {}")
s=s.replace("    for i, ((nn, lay, _, _), (x, y, w, net)) in enumerate(pins.items()):","    gl = {}\n    for k, v in linked.items():\n        for (x, y, lay, w, net) in v:\n            gl.setdefault((k[0], round(x, 2), round(y, 2)), set()).update(l for (_, _, l, _, _) in v)\n    for i, ((nn, lay, _, _), (x, y, w, net, cp, ly)) in enumerate(pins.items()):")
s=s.replace("ls = pcbnew.LSET(); ls.AddLayer(lay);","ls = pcbnew.LSET(); [ls.AddLayer(l) for l in (gl.get((nn, round(x, 2), round(y, 2))) or {lay})];")
s=s.replace("    r = pcbnew.PCB_SHAPE(b)\n","    nl = 0\n    for gi, (k, v) in enumerate(sorted(linked.items(), key=lambda kv: kv[0][0] + str(kv[0][1]))):\n        d = 0.6 * (gi + 1)\n        for a, c in zip(v, v[1:]):\n            nl += CN.add_wire(b, CN.ring_path(C, (a[0], a[1]), (c[0], c[1]), d), v[0][2], v[0][3], v[0][4].GetNetCode())\n    if E391:\n        NORM.update(CN.normalize(b)); NORM['links'] = nl; NORM['groups'] = len(linked)\n    r = pcbnew.PCB_SHAPE(b)\n",1)
s=s.replace("PINS = []\n","PINS = []\nNORM = {}\n",1)
s=s.replace('row["pins"] = clipped_board(lifted, cbp, nets, B)','row["pins"] = clipped_board(lifted, cbp, nets, B)\n        row["norm"] = dict(NORM)\n        row["clip_open"] = sum(R3.open_by_net(F.drc(cbp)).values())')
open(p,'w').write(s)
