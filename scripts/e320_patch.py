import re
s = open("scripts/e320_table.py").read()
a = s.index("def trunk_chips(net):")
b = s.index("recs = []")
new = '''def trunk_chips(net):
    """most chips whose pads of this net one same-layer connected piece of designer copper (no via) touches"""
    sg = segs.get(net, [])
    best = 0
    for lay in {t[5] for t in sg}:
        S = [t for t in sg if t[5] == lay]
        par_ = list(range(len(S)))
        def f(x):
            while par_[x] != x:
                par_[x] = par_[par_[x]]; x = par_[x]
            return x
        ends = collections.defaultdict(list)
        for i, t in enumerate(S):
            for p in ((round(t[0], 2), round(t[1], 2)), (round(t[2], 2), round(t[3], 2))):
                ends[p].append(i)
        for l_ in ends.values():
            for j in l_[1:]:
                par_[f(j)] = f(l_[0])
        comps = collections.defaultdict(list)
        for i in range(len(S)):
            comps[f(i)].append(S[i])
        for c in comps.values():
            chips = set()
            for px, py, ref in netpads[net]:
                if any(seg_d((px, py), (t[0], t[1]), (t[2], t[3])) < 0.3 for t in c):
                    chips.add(ref)
            best = max(best, len(chips))
    return best


'''
open("scripts/e320_table.py", "w").write(s[:a] + new + s[b:])
