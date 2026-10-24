def sub(f, a, b, cnt=1):
    s = open(f).read()
    assert s.count(a) == cnt, (f, a, s.count(a))
    open(f, "w").write(s.replace(a, b))


pi = "router/fr_keepout/plan_input.py"
sub(pi, "    obst, obst_ref = [], []\n", "    obst, obst_ref, obst_net = [], [], []\n")
sub(pi, "            obst_ref.append(fp.GetReference())\n", "            obst_ref.append(fp.GetReference())\n            obst_net.append(pd.GetNetname())\n")
sub(pi, '"obst_ref": obst_ref,', '"obst_ref": obst_ref, "obst_net": obst_net,')
m = "router/bundle_core/model.py"
sub(m, "        self.padc = {}", "        self.padnet = None  # E074: net name of each pad (same-net copper is no obstacle); None = off\n        self.padc = {}")
sub(m, "            if exempt_hit(rect, exempt):\n                continue\n            if _L.seg_rect(a, b, rect) < (",
    "            if exempt_hit(rect, exempt):\n                continue\n            if self.padnet and self.padnet[pi] == net:\n                continue\n            if _L.seg_rect(a, b, rect) < (")
sub("router/bundle_core/stubs.py", "        if exempt_hit(rect, exempt):\n            continue\n        if pt_rect(p, rect) < (ck.w",
    "        if exempt_hit(rect, exempt):\n            continue\n        if ck.padnet and ck.padnet[i] == net:\n            continue\n        if pt_rect(p, rect) < (ck.w")
sub("router/plan/follow.py", '    ck.padc = part_clearance(d, ck, LAST.get("path"))\n',
    '    ck.padc = part_clearance(d, ck, LAST.get("path"))\n    if len(d.get("obst_net") or ()) == len(ck.pads):\n        ck.padnet = d["obst_net"]\n')
sub("scripts/e074_pad_diag.py", "ck.padc = follow.part_clearance(d, ck, p)", 'ck.padc = follow.part_clearance(d, ck, p); ck.padnet = d["obst_net"]')
