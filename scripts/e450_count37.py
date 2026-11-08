"""E450: of karabas bf's 37 extra via-cause opens (E449 lists), how many are joined on a given routed board by
same-layer track copper alone (no via). usage: e450_count37.py <routed.kicad_pcb> [tol_mm]. Prints one JSON line."""
import json, re, sys, collections
R = "/home/advait/pcb-sandbox/runs/builder/e449/"
B = "karabas-nano_karabas-nano-revB"


def key(o):
    p = sorted([tuple(o["a"]), tuple(o["b"])])
    return (o["net"], tuple(round(v, 1) for v in p[0]), tuple(round(v, 1) for v in p[1]))


def spots():
    bf = json.load(open(R + "bf-" + B + ".json"))
    pl = json.load(open(R + "plain-" + B + ".json"))
    pk = {key(o) for o in pl["list"]}
    return [o for o in bf["list"] if key(o) not in pk and o["class"] == "via"]


def count(path, tol=0.25):
    txt = open(path).read()
    names = {int(a): b for a, b in re.findall(r'\(net (\d+) "([^"]*)"\)', txt)}
    segs = collections.defaultdict(list)
    for m in re.finditer(r'\(segment\s*\(start ([\d.-]+) ([\d.-]+)\)\s*\(end ([\d.-]+) ([\d.-]+)\)\s*\(width [\d.]+\)\s*\(layer "(\w\.Cu)"\)\s*\(net (\d+)\)', txt):
        x1, y1, x2, y2, l, n = m.groups()
        segs[names[int(n)]].append((float(x1), float(y1), float(x2), float(y2), l))
    out = collections.Counter()
    sp = spots()
    for o in sp:
        S = segs.get(o["net"], [])
        par = list(range(len(S)))

        def f(i):
            while par[i] != i:
                par[i] = par[par[i]]
                i = par[i]
            return i
        ends = [((s[0], s[1]), (s[2], s[3])) for s in S]
        for i in range(len(S)):
            for j in range(i):
                if S[i][4] != S[j][4]:
                    continue
                if any(abs(p[0] - q[0]) < tol and abs(p[1] - q[1]) < tol for p in ends[i] for q in ends[j]):
                    par[f(i)] = f(j)

        def at(pt):
            return {f(i) for i in range(len(S)) if any(abs(p[0] - pt[0]) < tol and abs(p[1] - pt[1]) < tol for p in ends[i])}
        A, Bq = at(o["a"]), at(o["b"])
        out["viafree"] += bool(A & Bq)
        out["both_ends_have_copper"] += bool(A) and bool(Bq)
    out["n"] = len(sp)
    return dict(out)


if __name__ == "__main__":
    print(json.dumps(count(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.25)))
