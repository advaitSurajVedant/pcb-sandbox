"""E393 throwaway: snap DSN wire ends to the centre of a same-net pad they lie on.
usage: e393_snap.py in.dsn out.dsn [tol_um]   prints JSON {ends, off, snapped}"""
import re, sys, json, math

src, dst = sys.argv[1], sys.argv[2]
tol = float(sys.argv[3]) if len(sys.argv) > 3 else 60.0
t = open(src).read()

# images: name -> {pin: (x, y)}
images = {}
for m in re.finditer(r'\(image ("[^"]+"|\S+)((?:.|\n)*?)\n    \)\n', t):
    pins = {}
    for p in re.finditer(r'\(pin \S+(?: \(rotate [-\d.]+\))? (\S+) ([-\d.]+) ([-\d.]+)\)', m.group(2)):
        pins[p.group(1)] = (float(p.group(2)), float(p.group(3)))
    images[m.group(1).strip('"')] = pins
# components
pads = {}
for cm in re.finditer(r'\(component ("[^"]+"|\S+)\n((?:\s+\(place .*\n)+)', t):
    img = cm.group(1).strip('"')
    for pm in re.finditer(r'\(place (\S+) ([-\d.]+) ([-\d.]+) (front|back) ([-\d.]+)', cm.group(2)):
        ref, x, y, side, rot = pm.group(1), float(pm.group(2)), float(pm.group(3)), pm.group(4), float(pm.group(5))
        for pn, (px, py) in images.get(img, {}).items():
            if side == "back":
                px = -px
            a = math.radians(rot)
            if side == "back":
                a = -a
            X = x + px * math.cos(a) - py * math.sin(a)
            Y = y + px * math.sin(a) + py * math.cos(a)
            pads[(ref.strip('"'), pn)] = (X, Y)
netpins = {}
for nm in re.finditer(r'\n    \(net (\S+|"[^"]+")\n\s+\(pins ([^)]*)\)', t):
    for pin in nm.group(2).split():
        r, _, p = pin.rpartition("-")
        netpins.setdefault(nm.group(1).strip('"'), []).append(pads.get((r, p)))
for vm in re.finditer(r'\(via ("[^"]+"|\S+)\s+([-\d.]+) ([-\d.]+) \(net ("[^"]+"|\S+?)\)', t):
    netpins.setdefault(vm.group(4).strip('"'), []).append((float(vm.group(2)), float(vm.group(3))))
seen = {}
stats = {"ends": 0, "off": 0, "snapped": 0, "nopad": 0}


def fix(m):
    pre, w, pts, net, post = m.group(1), m.group(2), m.group(3), m.group(4).strip('"'), m.group(5)
    v = [float(a) for a in pts.split()]
    cs = [c for c in netpins.get(net, []) if c]
    sn = seen.setdefault(net, [])
    for i in (0, len(v) - 2):
        stats["ends"] += 1
        cand = cs + sn
        best = min(cand, key=lambda c: math.hypot(c[0] - v[i], c[1] - v[i + 1]), default=None)
        if best is not None and math.hypot(best[0] - v[i], best[1] - v[i + 1]) < tol:
            if math.hypot(best[0] - v[i], best[1] - v[i + 1]) > 0.05:
                stats["off"] += 1
            v[i], v[i + 1] = best
            stats["snapped"] += 1
        else:
            sn.append((v[i], v[i + 1]))
    return pre + w + "  " + " ".join(("%.1f" % a) for a in v) + ")(net " + m.group(4) + ")" + post


out = re.sub(r'(\(wire \(path \S+ )([\d.]+)  ([-\d. ]+)\)\(net ("[^"]+"|\S+?)\)(\(type \w+\)\))',
             lambda m: fix(m), t)
open(dst, "w").write(out)
print(json.dumps(stats), len(pads))
