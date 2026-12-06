"""E584 item 3: rotation difference ours v designer over ALL parts of bobc, ExG, 120-channel (E583 data).
Geometric: pads matched by number, centred on their centroid; ours rotated k*90 (mirrored in x first when sides
differ) must land on the designer's pads (tol 0.15 mm). k=0 fits -> 0. Else the fitting k; if the designer's pad
POSITION set is itself invariant under k (symmetric footprint, e.g. any 2-pin part for k=180) -> 0.
No fit -> 'other'. Output runs/e584/rotation.md + rotation.json."""
import importlib.util, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, "scripts")
import e583_paired as P

TOL = 0.15


def cen(pads):
    return sum(p[1] for p in pads) / len(pads), sum(p[2] for p in pads) / len(pads)


def rot(x, y, k):
    return [(x, y), (-y, x), (-x, -y), (y, -x)][k]


def classify(fo, fd):
    po = {n: (x, y) for n, x, y in fo["pads"]}
    pd = {n: (x, y) for n, x, y in fd["pads"]}
    com = [n for n in po if n in pd]
    if len(com) < 2:
        return "n/a"
    co = [(n, *po[n]) for n in com]; cd = [(n, *pd[n]) for n in com]
    (ox, oy), (dx, dy) = cen(co), cen(cd)
    mir = fo["side"] != fd["side"]
    fits = []
    for k in range(4):
        err = 0.0
        for (n, x, y), (_, x2, y2) in zip(co, cd):
            a, b = x - ox, y - oy
            if mir:
                a = -a
            a, b = rot(a, b, k)
            err = max(err, math.hypot(a - (x2 - dx), b - (y2 - dy)))
        if err <= TOL:
            fits.append(k)
    if not fits:
        return "other"
    k = 0 if 0 in fits else fits[0]
    if k and len(com) == 2:  # 2-pin parts: any turn counts 0 (interchangeable ends); >=3 pads: pin numbers decide
        pos = [(x - dx, y - dy) for _, x, y in cd]
        inv = all(any(math.hypot(a - p[0], b - p[1]) <= TOL for p in pos) for a, b in (rot(x, y, k) for x, y in pos))
        if inv:
            k = 0
    return k * 90


def main():
    out = {}
    md = ["# E584 item 3: rotation difference ours v designer, all parts (geometry, not the rotation field)\n",
          "Test: pads matched by number, centred; ours rotated 0/90/180/270 (x-mirrored first if sides differ) must hit "
          "the designer's pads within %.2f mm. 2-pin parts count 0 for any turn the pad positions allow (ends "
          "interchangeable); parts with 3+ pads keep their turn (pin numbers decide, even if the pad pattern is symmetric). 'other' = no turn fits (different footprint or flipped); "
          "'n/a' = <2 shared pads.\n" % TOL]
    tot = defaultdict(lambda: [0, 0.0, 0.0])  # class -> parts, conn ends, ours-only open ends
    for board in P.BOARDS:
        fo, bo, wo, ao = P.load("ours", board)
        fd, _, wd, ad = P.load("des", board)
        no = defaultdict(list); nd = Counter()
        for it in ao["list"]:
            no[it["net"]].append(it)
        for it in ad["list"]:
            nd[it["net"]] += 1
        end_oo = Counter()
        for net, items in no.items():
            w = max(0, len(items) - nd.get(net, 0)) / len(items)
            for it in items:
                end_oo[P.who(wo, *it["a"])] += w; end_oo[P.who(wo, *it["b"])] += w
        rat = P.ap.ratsnest(P.ap.parse_board(Path(P.ROOT["ours"]) / board / "placed.kicad_pcb"), max_pads=5000)
        conn = Counter()
        for r_ in rat:
            conn[P.who(wo, r_[0], r_[1])] += 1; conn[P.who(wo, r_[2], r_[3])] += 1
        cls = defaultdict(lambda: [0, 0.0, 0.0])
        for ref in fo:
            if ref not in fd or ref not in conn:
                continue
            c = classify(fo[ref], fd[ref])
            cls[c][0] += 1; cls[c][1] += conn[ref]; cls[c][2] += end_oo[ref]
            t = tot[c]; t[0] += 1; t[1] += conn[ref]; t[2] += end_oo[ref]
        out[board] = {str(k): v for k, v in cls.items()}
        md.append("## %s\n| class | parts | conn ends | share of conn ends | ours-only open ends | open rate |\n|---|---|---|---|---|---|" % board)
        T = sum(v[1] for v in cls.values())
        for k in sorted(cls, key=str):
            v = cls[k]
            md.append("| %s | %d | %d | %.2f | %.1f | %.3f |" % (k, v[0], v[1], v[1] / T, v[2], v[2] / max(1, v[1])))
        md.append("")
    T = sum(v[1] for v in tot.values()); N = sum(v[0] for v in tot.values())
    md.append("## total\n| class | parts | conn ends | share of conn ends | ours-only open ends | open rate |\n|---|---|---|---|---|---|")
    for k in sorted(tot, key=str):
        v = tot[k]
        md.append("| %s | %d | %d | %.2f | %.1f | %.3f |" % (k, v[0], v[1], v[1] / T, v[2], v[2] / max(1, v[1])))
    a, z = tot.get(180, [0, 0, 0]), tot.get(0, [0, 0, 0])
    ra, rz = a[2] / max(1, a[1]), z[2] / max(1, z[1])
    md.append("\nShare of parts 180 off = %.0f%% (%d of %d); their ours-only open rate v 0-degree parts = %.3f v %.3f." %
              (100 * a[0] / N, a[0], N, ra, rz))
    Path("runs/e584/rotation.md").write_text("\n".join(md) + "\n")
    Path("runs/e584/rotation.json").write_text(json.dumps({"boards": out, "total": {str(k): v for k, v in tot.items()}}, indent=1))
    print(md[-1])
    print({str(k): v[0] for k, v in tot.items()})


if __name__ == "__main__":
    main()
