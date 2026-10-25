p="router/bundle_finish/blocked.py"
s=open(p).read()
s=s.replace("(hr + self.w / 2 + self.hc, hard if npth else None)","(hr + self.w / 2 + self.hc + 0.7 * cell, hm if npth else None)")
s=s.replace("        for hx, hy, hr, npth in self.holes:","        hm = np.zeros((self.nx, self.ny), bool)\n        for hx, hy, hr, npth in self.holes:")
s=s.replace("                                hard[:, x, y] += 1","                                hm[x, y] = True")
s=s.replace("        starts = [(a[0]","        hard[:, hm] += 1   # NPTH keep-out stays closed even at a pad's mouth\n        starts = [(a[0]",1)
open(p,"w").write(s)
