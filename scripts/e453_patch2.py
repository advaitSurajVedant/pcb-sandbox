p = 'router/fr_keepout/lanes.py'
s = open(p).read()
s = s.replace("def _e453_bend(poly, m, T, h, ck, layer):", "def _e453_bend(poly, m, T, h, ck, layer, net=None):", 1)
s = s.replace("    r = ck.w / 2 + ck.c\n    lt = lambda", "    r = ck.w / 2 + getattr(ck, 'cp', ck.c)\n    pn = getattr(ck, 'padnet', None)\n    lt = lambda", 1)
s = s.replace("    for rect, ly in ck.pads:\n        if ly and layer not in ly:\n            continue\n        cs =",
              "    for pi_, (rect, ly) in enumerate(ck.pads):\n        if ly and layer not in ly:\n            continue\n        if pn and net is not None and pi_ < len(pn) and pn[pi_] == net:\n            continue\n        cs =", 1)
s = s.replace('_e453_bend(poly, mid, T, grid.cell * E448_LEAD, ck, p["layer"])', '_e453_bend(poly, mid, T, grid.cell * E448_LEAD, ck, p["layer"], net)', 1)
open(p, 'w').write(s)
p = 'scripts/e453_s1.py'
s = open(p).read()
s = s.replace("from router.fr_keepout import lanes as L, lane_ribbon_lay as LR", "from router.fr_keepout import lanes as L, lane_ribbon_lay as LR\nfrom router.bundle_core import model as M", 1)
s = s.replace("orig_v = L.Checker.violations", "orig_v = M.Checker.violations").replace("L.Checker.violations = viol", "M.Checker.violations = viol")
s = s.replace("r = self.w / 2 + self.c\n", "r = self.w / 2 + self.cp\n", 1)
s = s.replace("            for rect, ly in self.pads:\n                if ly and layer not in ly:\n                    continue\n                if L.seg_rect",
              "            for pi_, (rect, ly) in enumerate(self.pads):\n                if ly and layer not in ly:\n                    continue\n                if self.padnet and self.padnet[pi_] == net:\n                    continue\n                if L.seg_rect", 1)
open(p, 'w').write(s)
