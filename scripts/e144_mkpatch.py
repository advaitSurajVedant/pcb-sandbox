"""Builds runs/builder/e144/autopsy.patch (unified diff against tools/autopsy.py) for the owner's RFC; tools/ is not edited.
Then checks the patched copy on ExG (net-level bundles, plane wire by stack position)."""
import difflib, math, sys
from pathlib import Path

src = Path("tools/autopsy.py").read_text()
new = src

def sub(old, rep):
    global new
    assert new.count(old) == 1, old[:50]
    new = new.replace(old, rep)

# 1. stack order: designer files call inner layers "InnerN"; sort them like "InN"
sub('m = re.match(r"In(\\d+)\\.Cu", name)', 'm = re.match(r"In(?:ner)?(\\d+)\\.Cu", name)')

# 2. planes by stack position (index into the board's copper layer list), not by name
sub('''    return {k: sorted(v[1]) for k, v in per.items() if k and k not in ("F.Cu", "B.Cu") and v[0] / area > 0.33}
''', '''    # keyed by the layer's place in the stack (F.Cu 0, inner layers in order, B.Cu last), so a board that names its inner
    # layers "Inner1" and one that names them "In1" compare: layer index -> zone nets
    return {d["layers"].index(k): sorted(v[1]) for k, v in per.items()
            if k and k not in ("F.Cu", "B.Cu") and v[0] / area > 0.33}
''')
sub('''        name = b["layers"][t[5]] if 0 <= t[5] < len(b["layers"]) else ""
        if name in planes and b["nets"][t[6]] not in planes[name]:''',
    '''        if t[5] in planes and b["nets"][t[6]] not in planes[t[5]]:''')
sub('''        res["plane_layers"] = sorted(planes)''', '''        res["plane_layers"] = [d["layers"][i] for i in sorted(planes)]''')

# 3. net-level bundles beside the old count
sub('''    return res


def via_plan_only(''', '''    try:
        res.update(_bundles_net(input_path, bi, ours_1, des_1))
    except Exception:   # noqa: the old count stays when the net-level pass fails
        pass
    return res


def via_plan_only(''')
sub('''def via_plan_only(''', '''def _bundles_net(input_path, bi, ours_1, des_1, max_parts=6, min_n=3):
    """Bundles counted by whole signals shared by two parts (nets with at most max_parts parts; a signal that passes
    through a 2-pad part counts for the parts at both far ends), not by minimum-spanning-tree links: a signal that also goes
    to a resistor or a third pin is chained through them and the pair vanishes from the tree. A part's pad rows
    (two-row connectors) are split unless the split would leave a row under min_n signals. -> bundles_net, bundle_connections_net,
    bundle_one_layer_net {order_test, ours, designer}."""
    own = _pad_owners(input_path)
    npads = {}
    for lst in own.values():
        for it in lst:
            npads[it[2]] = npads.get(it[2], 0) + 1
    pads, by_part = {}, {}
    for p in bi["pads"]:
        o = _near(own, p[0], p[1])
        if o and p[7]:
            pads.setdefault(p[7], {}).setdefault(o[2], []).append((p[0], p[1]))
            by_part.setdefault(o[2], set()).add(p[7])
    groups = {}
    for n, parts in pads.items():
        if len(parts) > max_parts:
            continue
        ends = {r: (pl, None) for r, pl in parts.items() if npads.get(r, 0) > 2}
        for r in [r for r in parts if npads.get(r, 0) == 2]:
            for n2 in by_part[r]:
                if n2 == n or len(pads[n2]) > max_parts:
                    continue
                for r2, pl2 in pads[n2].items():
                    if npads.get(r2, 0) > 2 and r2 not in ends:
                        ends[r2] = (pl2, r)
        refs = sorted(ends)
        for ia in range(len(refs)):
            for ib in range(ia + 1, len(refs)):
                a, b2 = refs[ia], refs[ib]
                if ends[a][1] and ends[b2][1]:
                    continue
                best = min((math.hypot(x[0] - y[0], x[1] - y[1]), x, y) for x in ends[a][0] for y in ends[b2][0])
                groups.setdefault((a, b2), []).append((n, best[1], best[2]))

    def rows_of(pts):
        xs, ys = {round(p[0], 1) for p in pts}, {round(p[1], 1) for p in pts}
        k = 1 if len(xs) >= len(ys) else 0
        vals = sorted({round(p[k], 1) for p in pts})
        cl, cur = [], [vals[0]]
        for v in vals[1:]:
            if v - cur[-1] > 1.2:
                cl.append(cur)
                cur = [v]
            else:
                cur.append(v)
        cl.append(cur)
        return k, [(c[0], c[-1]) for c in cl]

    tot = {"b": 0, "c": 0, "kept": 0, "ours": 0, "des": 0}
    for items in groups.values():
        parts = [items]
        if len(items) >= 2:
            ka, ra = rows_of([e[1] for e in items])
            kb, rb = rows_of([e[2] for e in items])
            if len(ra) > 1 or len(rb) > 1:
                sp = {}
                for e in items:
                    ia = next((k for k, r in enumerate(ra) if r[0] - 0.05 <= e[1][ka] <= r[1] + 0.05), 0)
                    ib = next((k for k, r in enumerate(rb) if r[0] - 0.05 <= e[2][kb] <= r[1] + 0.05), 0)
                    sp.setdefault((ia, ib), []).append(e)
                parts = list(sp.values())
                if len(items) >= min_n and sum(len(g) for g in parts if len(g) >= min_n) < len(items):
                    parts = [items]
        for g in parts:
            if len(g) < min_n:
                continue
            dx = sum(e[2][0] - e[1][0] for e in g) / len(g)
            dy = sum(e[2][1] - e[1][1] for e in g) / len(g)
            L = math.hypot(dx, dy)
            if L < 1e-6:
                continue
            px, py = -dy / L, dx / L
            oa = sorted(range(len(g)), key=lambda k: g[k][1][0] * px + g[k][1][1] * py)
            ob = sorted(range(len(g)), key=lambda k: g[k][2][0] * px + g[k][2][1] * py)
            rk = {k: r for r, k in enumerate(ob)}
            keep = _lis([rk[k] for k in oa])
            names = [g[oa[q]][0] for q in keep]
            tot["b"] += 1
            tot["c"] += len(g)
            tot["kept"] += len(keep)
            tot["ours"] += sum(1 for nm in names if ours_1 and nm in ours_1)
            tot["des"] += sum(1 for nm in names if des_1 and nm in des_1)
    return {"bundles_net": tot["b"], "bundle_connections_net": tot["c"],
            "bundle_one_layer_net": {"order_test": tot["kept"], "ours": tot["ours"],
                                     "designer": tot["des"] if des_1 is not None else None}}


def via_plan_only(''')
sub('''"bundle_connections", "one_layer", "crossers", "bundle_one_layer", "plane_layers",''',
    '''"bundle_connections", "one_layer", "crossers", "bundle_one_layer", "plane_layers",
                                 "bundles_net", "bundle_connections_net", "bundle_one_layer_net",''')

Path("runs/builder/e144/autopsy_patched.py").write_text(new)
diff = "".join(difflib.unified_diff(src.splitlines(True), new.splitlines(True), "a/tools/autopsy.py", "b/tools/autopsy.py"))
Path("runs/builder/e144/autopsy.patch").write_text(diff)
print(len(diff.splitlines()), "diff lines")
