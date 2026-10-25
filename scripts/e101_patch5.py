p="router/bundle_finish/blocked.py"
s=open(p).read()
s=s.replace('''                        self.holes.append((q.x / MM, q.y / MM, max(dr.x, dr.y) / MM / 2,
                                           pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH))''','''                        lc = pd.GetLocalClearance()
                        lc = (lc if isinstance(lc, int) else 0) / MM   # a pad's own clearance (4.3 mm on P8000 mounting holes)
                        self.holes.append((q.x / MM, q.y / MM, max(dr.x, dr.y) / MM / 2,
                                           pd.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH, max(self.hc, lc)))''')
s=s.replace("for hx, hy, hr, npth in self.holes:","for hx, hy, hr, npth, hc in self.holes:")
s=s.replace("self.via / 2 + self.hc + 0.5","self.via / 2 + hc + 0.5").replace("self.w / 2 + self.hc + 0.7","self.w / 2 + hc + 0.7")
open(p,"w").write(s)
