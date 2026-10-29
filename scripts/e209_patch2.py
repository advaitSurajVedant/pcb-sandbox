p='router/core/ribpath.py'
s=open(p).read()
s=s.replace("reach1, reach1b, max_pops=400000):","reach1, reach1b, max_pops=400000, skip_a=(0.0, 0.0), skip_b=(0.0, 0.0)):")
s=s.replace("""    def sources1(c0, e_, r0, r1):
        out = []
        t = 0.9
""","""    def sources1(c0, e_, r0, r1, sk=0.0):
        out = []
        t = 0.9 if sk < 0.05 else sk + 1.0
        r1 = max(r1, t + 0.5)
        r0 = max(r0, t)
""")
s=s.replace("""    def sources(c0, e_, r0, r1):
        both = sources1(c0, e_, r0, r1) + sources1(c0, (-e_[0], -e_[1]), r0, r1)
        return both
    srcs, tgts = sources(start, tip_dir_a, reach0, reach1), sources(end, tip_dir_b, reach0b, reach1b)""","""    def sources(c0, e_, r0, r1, sk):
        return sources1(c0, e_, r0, r1, sk[0]) + sources1(c0, (-e_[0], -e_[1]), r0, r1, sk[1])
    srcs, tgts = sources(start, tip_dir_a, reach0, reach1, skip_a), sources(end, tip_dir_b, reach0b, reach1b, skip_b)""")
# the scan must pass over the outer row pads: break only when blocked beyond the skip
s=s.replace("            if not (0 <= i < field.nx and 0 <= j < field.ny) or ms[i, j]:\n                break","            if not (0 <= i < field.nx and 0 <= j < field.ny) or ms[i, j]:\n                break")
open(p,'w').write(s)
p='router/core/ribbons.py'
s=open(p).read()
s=s.replace("""            ra, rb = ESC + fan_spread""","""            ska, skb = skips(ea, ca, ea_dir), skips(eb, cb, eb_dir)
            ra, rb = ESC + fan_spread""")
s=s.replace("ra + 3.0, rb + 3.0)","ra + 3.0, rb + 3.0, skip_a=ska, skip_b=skb)")
s=s.replace("def fan_spread(","""def skips(ends, c0, e_):
    \"\"\"how far the outermost pad centres reach out of the row centre along e_ (+side, -side); 0 for a single row\"\"\"
    pr = [(e[0] - c0[0]) * e_[0] + (e[1] - c0[1]) * e_[1] for e in ends]
    return (max(0.0, max(pr)), max(0.0, -min(pr)))


def fan_spread(""",1)
s=s.replace("eA = min(ESC, P.S[1]) if len(ea) >= 2 else 0.0","eA = (P.S[1] if max(skips(ea, ca, row_dir(raw, ea))) > 0.05 else min(ESC, P.S[1])) if len(ea) >= 2 else 0.0")
s=s.replace("eB = min(ESC, P.len - P.S[-2]) if len(eb) >= 2 else 0.0","eB = (P.len - P.S[-2] if max(skips(eb, cb, row_dir(raw[::-1], eb))) > 0.05 else min(ESC, P.len - P.S[-2])) if len(eb) >= 2 else 0.0")
open(p,'w').write(s)
