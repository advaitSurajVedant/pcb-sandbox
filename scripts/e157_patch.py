p = "router/fr_keepout/e136.py"
s = open(p).read()
old = '    conns.sort(key=lambda c: math.dist(c["a"], c["b"]))\n'
new = old + '''    if os.environ.get("E157_SEED"):   # E157 (default off): bundles = connections between the same two parts, shuffled by seed; inside a bundle shortest first
        import random
        pos = {}
        for fp in b.GetFootprints():
            for pd in fp.Pads():
                p_ = pd.GetPosition()
                pos[(round(p_.x / 1e6, 3), round(p_.y / 1e6, 3))] = fp.GetReference()

        def _ref(xy):
            return pos.get((round(xy[0], 3), round(xy[1], 3)), "?")
        grp = defaultdict(list)
        for c in conns:
            grp[frozenset((_ref(c["a"]), _ref(c["b"])))].append(c)
        keys = sorted(grp, key=lambda k: sorted(k))
        random.Random(int(os.environ["E157_SEED"])).shuffle(keys)
        conns = [c for k in keys for c in grp[k]]
        os.environ["E157_BUNDLES"] = str(sum(1 for k in keys if len(grp[k]) >= 2))
'''
assert old in s
s = s.replace(old, new, 1)
s = s.replace('    st["left"] = len(still)\n', '    st["left"] = len(still)\n    st["bundles2"] = int(os.environ.get("E157_BUNDLES", "-1"))\n', 1)
open(p, "w").write(s)
