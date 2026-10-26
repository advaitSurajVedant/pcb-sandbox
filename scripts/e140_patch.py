from pathlib import Path
p = Path("router/fr_keepout/e140_take.py")
s = p.read_text()
old = '    st["T_nets"] = len(rem)\n'
new = '''    st["T_nets"] = len(rem)
    if arm == "N" or arm.startswith("K"):
        rem = set()
        crossing = []   # per left connection: {layer: set(nets crossing its line on that layer)}
        for ln in left:
            a, c = (ln[0], ln[1]), (ln[2], ln[3])
            per = defaultdict(set)
            for n, ss in segs.items():
                if n == ln[4]:
                    continue
                for s_ in ss:
                    if _cross(a, c, (s_[1], s_[2]), (s_[3], s_[4])):
                        per[s_[0]].add(n)
            crossing.append(per)
        if arm == "N":   # one free lane per left connection: the layer with fewest crossers (layers with none cost nothing)
            layers = {s_[0] for ss in segs.values() for s_ in ss}
            for per in crossing:
                if per:
                    rem |= min((per.get(l_, set()) for l_ in layers), key=len)
        else:   # K<pct>: rank nets by left connections crossed; take back from the top until pct% of planned connections are gone
            pct = float(arm[1:] or 25)
            allc = A.ratsnest(A.parse_board(str(inp)))
            conn, lft = defaultdict(int), defaultdict(int)
            for c_ in allc:
                conn[c_[4]] += 1
            for c_ in left:
                lft[c_[4]] += 1
            weight = {n: conn[n] - lft[n] for n in segs}
            tot = sum(weight.values())
            score = defaultdict(int)
            for per in crossing:
                for n in set().union(*per.values()) if per else ():
                    score[n] += 1
            gone = 0
            for n in sorted(score, key=lambda k_: -score[k_]):
                if gone >= pct / 100.0 * tot:
                    break
                rem.add(n)
                gone += weight.get(n, 0)
            st["K_planned_total"] = tot
        st["sel_nets"] = len(rem)
'''
assert old in s
s = s.replace(old, new, 1)
p.write_text(s)
