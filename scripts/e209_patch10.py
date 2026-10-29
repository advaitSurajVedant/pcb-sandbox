f='router/core/ribbons.py'
s=open(f).read()
old='''            ptsA = RP.find(fld, lay_try, rad, set(bd["nets"]), ca, ea_dir, cb, eb_dir, c.clr / MM, c.edge_clr / MM, ESC, ESC + 3.0)'''
new='''            ra, rb = ESC + fan_spread(ea, ca, ea_dir, lp0) + 0.5, ESC + fan_spread(eb, cb, eb_dir, lp0) + 0.5
            ptsA = RP.find(fld, lay_try, rad, set(bd["nets"]), ca, ea_dir, cb, eb_dir, c.clr / MM, c.edge_clr / MM, ra, rb, ra + 3.0, rb + 3.0)'''
assert old in s
s=s.replace(old,new)
s=s.replace('''def escape(raw, ends):''','''def fan_spread(ends, c0, e_, lp):
    """largest sideways move a wire makes from its pad to its lane (pads sorted sideways, lanes at pitch lp)"""
    q = sorted((e[0] - c0[0]) * (-e_[1]) + (e[1] - c0[1]) * e_[0] for e in ends)
    n = len(q)
    return max(abs(q[k] - (k - (n - 1) / 2) * lp) for k in range(n))


def escape(raw, ends):''',1)
open(f,'w').write(s)
f='router/core/ribpath.py'
s=open(f).read()
s=s.replace('def find(field, layer, rad, nets, start, tip_dir_a, end, tip_dir_b, clr, edge_clr, reach0, reach1, max_pops=400000):','def find(field, layer, rad, nets, start, tip_dir_a, end, tip_dir_b, clr, edge_clr, reach0, reach0b, reach1, reach1b, max_pops=400000):')
s=s.replace('''    def sources(c0, e_):
        out = []
        t = reach0
        while t <= reach1 + 1e-9:''','''    def sources(c0, e_, r0, r1):
        out = []
        t = r0
        while t <= r1 + 1e-9:''')
s=s.replace('sources(start, tip_dir_a), sources(end, tip_dir_b)','sources(start, tip_dir_a, reach0, reach1), sources(end, tip_dir_b, reach0b, reach1b)')
s=s.replace('g0 = (t - reach0) / G * 0.3','g0 = (t - reach0) / G * 0.3')
open(f,'w').write(s)
