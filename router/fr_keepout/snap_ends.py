"""E394: make every wire we hand Freerouting creditable. snap_dsn(text, tol_um=10) -> (text, stats).
Freerouting credits a wire to a pad only if the wire end is exactly on the pad centre and on a layer the pad has.
 1. a wire end within tol_um of a same-net pad or via centre moves onto that centre (1 decimal, um); an end near an
    earlier free end of the same net joins it (same rule as scripts/e393_snap.py; back parts mirror x).
 2. a wire end on a same-net pad (<= 1 um) with no copper on the wire's layer and no same-net via there: a via is added
    at the pad centre when it fits (clear of other-net pads, wires and vias by the DSN clearance); else that end segment
    is dropped (2-point wire: the wire; longer path: its end point) so Freerouting routes it.
Works on DSN text only (um, y as written); the inserted via has the wire's type."""
import math
import os
import re

_NET = r'("[^"]+"|[^\s()]+)'


def _pads(t):
    """-> (pads {net: [(x, y, layers, hx, hy)]}, vias {net: [(x, y, r)]}, wires [(net, layer, w, pts)]) in DSN units."""
    stk = {}
    for m in re.finditer(r'\(padstack (\S+)((?:.|\n)*?)\n    \)\n', t):
        body = m.group(2)
        ext = [0.0, 0.0]
        for sm in re.finditer(r'\(shape \((circle|rect|path|polygon|oval) (\S+)([^)]*)\)', body):
            nums = [float(a) for a in sm.group(3).split()]
            if sm.group(1) == "circle":
                ext = [max(ext[0], nums[0] / 2)] * 2 if False else [max(ext[0], nums[0] / 2), max(ext[1], nums[0] / 2)]
            elif sm.group(1) == "rect" and len(nums) >= 4:
                ext = [max(ext[0], abs(nums[0]), abs(nums[2])), max(ext[1], abs(nums[1]), abs(nums[3]))]
            elif os.environ.get("PCB_E394_FANOUT") == "1" and sm.group(1) in ("polygon", "path") and len(nums) >= 5:
                xs, ys = nums[1::2], nums[2::2]  # first number is the aperture width; per-axis half extent
                ext = [max(ext[0], max(abs(a) for a in xs)), max(ext[1], max(abs(a) for a in ys))]
            else:
                a = max([abs(n) for n in nums] or [0.0])
                ext = [max(ext[0], a), max(ext[1], a)]
        stk[m.group(1).strip('"')] = (set(re.findall(r'\(shape \((?:circle|rect|path|polygon|oval) (\S+)', body)), ext)
    images = {}
    for m in re.finditer(r'\(image ("[^"]+"|\S+)((?:.|\n)*?)\n    \)\n', t):
        pins = {}
        for p in re.finditer(r'\(pin (\S+)(?: \(rotate [-\d.]+\))? (\S+) ([-\d.]+) ([-\d.]+)\)', m.group(2)):
            pins[p.group(2)] = (stk.get(p.group(1).strip('"')) or (None, [0.0, 0.0]), float(p.group(3)), float(p.group(4)))
        images[m.group(1).strip('"')] = pins
    lnames = re.findall(r'\n    \(layer ("[^"]+"|\S+)', t.split('(padstack', 1)[0])
    mirror = dict(zip(lnames, lnames[::-1]))
    where = {}
    for cm in re.finditer(r'\(component ("[^"]+"|\S+)\n((?:\s+\(place .*\n)+)', t):
        img = cm.group(1).strip('"')
        for pm in re.finditer(r'\(place (\S+) ([-\d.]+) ([-\d.]+) (front|back) ([-\d.]+)', cm.group(2)):
            ref, x, y, side, rot = pm.group(1).strip('"'), float(pm.group(2)), float(pm.group(3)), pm.group(4), float(pm.group(5))
            for pn, ((ly, ext), px, py) in images.get(img, {}).items():
                a = math.radians(rot)
                if side == "back":
                    ly = {mirror.get(l, l) for l in ly} if ly else ly  # padstack layers are for the front side
                    px = -px  # back part: mirror x, then rotate by +rot (checked on PSLab C32, rot 90)
                if rot % 90:
                    hx = hy = max(ext)
                elif round(rot / 90.0) % 2:
                    hx, hy = ext[1], ext[0]
                else:
                    hx, hy = ext
                where[(ref, pn)] = (x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a), ly, hx, hy)
    pads, vias = {}, {}
    for nm in re.finditer(r'\n    \(net ' + _NET + r'\n\s+\(pins ([^)]*)\)', t):
        for pin in nm.group(2).split():
            r, _, p = pin.rpartition("-")
            if (r, p) in where:
                pads.setdefault(nm.group(1).strip('"'), []).append(where[(r, p)])
    for vm in re.finditer(r'\(via ("[^"]+"|\S+)\s+([-\d.]+) ([-\d.]+) \(net ' + _NET + r'\)', t):
        vias.setdefault(vm.group(4).strip('"'), []).append((float(vm.group(2)), float(vm.group(3)), 0.0))
    return pads, vias


def _seg_d(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    ll = dx * dx + dy * dy
    u = 0.0 if ll == 0 else max(0.0, min(1.0, ((px - a[0]) * dx + (py - a[1]) * dy) / ll))
    return math.hypot(px - a[0] - u * dx, py - a[1] - u * dy)


_WRE = r'(\(wire \(path )(\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ' + _NET + r'\)((?:\s*\(type \w+\))?)\)'


def split_tjunctions(text, tol_um=25.0, keep=None):
    """A wire end that lands within tol_um of the body of another same-net wire on its layer (no shared vertex) is moved onto
    that body and the body gets a vertex there, so the DSN shows the join KiCad sees. -> (text, n_joined)."""
    ms = list(re.finditer(_WRE, text))
    W = []
    for m in ms:
        v = [float(a) for a in m.group(4).split()]
        W.append([m.group(5).strip('"'), m.group(2), [(v[i], v[i + 1]) for i in range(0, len(v) - 1, 2)]])
    orig = [list(w[2]) for w in W]
    n = 0
    for i, (nn, ly, pts) in enumerate(W):
        if len(pts) < 2:
            continue
        for e in (0, len(pts) - 1):
            x, y = pts[e]
            if any(j != i and nn2 == nn and ly2 == ly and any(math.hypot(x - a, y - b) <= 1.0 for a, b in p2)
                   for j, (nn2, ly2, p2) in enumerate(W)):
                continue  # already shares a vertex
            if any(math.hypot(x - a, y - b) <= 15.0 for a, b in (keep or {}).get(nn, [])):
                continue  # on a pad or via: the pad snap handles it
            best = None
            for j, (nn2, ly2, p2) in enumerate(W):
                if j == i or nn2 != nn or ly2 != ly:
                    continue
                for k in range(len(p2) - 1):
                    a, b = p2[k], p2[k + 1]
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    ll = dx * dx + dy * dy
                    if ll == 0:
                        continue
                    u = ((x - a[0]) * dx + (y - a[1]) * dy) / ll
                    if not 0.0 < u < 1.0:
                        continue
                    q = (a[0] + u * dx, a[1] + u * dy)
                    d = math.hypot(x - q[0], y - q[1])
                    if d <= tol_um and (best is None or d < best[0]):
                        best = (d, j, k, q)
            if best:
                _, j, k, q = best
                W[j][2].insert(k + 1, q)
                pts[e] = q
                n += 1
    it = iter(W)
    io = iter(orig)

    def rep(m):
        nn, ly, pts = next(it)
        if pts == next(io):
            return m.group(0)
        return m.group(1) + m.group(2) + " " + m.group(3) + "  " + " ".join("%.1f %.1f" % q for q in pts) + ")(net " + m.group(5) + ")" + m.group(6) + ")"
    return re.sub(_WRE, rep, text), n


def snap_via_xp(text, tol_um=10.0):
    """E399 (env E399VIA=1): move a same-net via centre, or a clip boundary pin XPn (its placement), onto the nearest wire
    end of its net within tol_um, so the wire end meets it exactly. -> (text, {"vias": n, "xp": n})."""
    ends = {}
    for m in re.finditer(r'\(wire \(path (\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ' + _NET, text):
        v = [float(a) for a in m.group(3).split()]
        if len(v) >= 4:
            ends.setdefault(m.group(4).strip('"'), []).extend([(v[0], v[1]), (v[-2], v[-1])])
    st = {"vias": 0, "xp": 0}

    def near(net, x, y):
        best = min(ends.get(net, []), key=lambda c: math.hypot(c[0] - x, c[1] - y), default=None)
        if best is not None and 0 < math.hypot(best[0] - x, best[1] - y) <= tol_um:
            return best
        return None

    def rv(m):
        net = m.group(4).strip('"')
        b = near(net, float(m.group(2)), float(m.group(3)))
        if not b:
            return m.group(0)
        st["vias"] += 1
        return "(via %s %.1f %.1f (net %s)" % (m.group(1), b[0], b[1], m.group(4))
    text = re.sub(r'\(via ("[^"]+"|\S+)\s+([-\d.]+) ([-\d.]+) \(net ' + _NET + r'\)', rv, text)
    xnet = {}
    for nm in re.finditer(r'\n    \(net ' + _NET + r'\n\s+\(pins ([^)]*)\)', text):
        for pin in nm.group(2).split():
            r, _, pn = pin.rpartition("-")
            if re.fullmatch(r'XP\d+', r):
                xnet[r] = nm.group(1).strip('"')

    def rx(m):
        ref = m.group(1).strip('"')
        b = near(xnet.get(ref, ""), float(m.group(2)), float(m.group(3)))
        if not b:
            return m.group(0)
        st["xp"] += 1
        return "(place %s %.6f %.6f %s" % (m.group(1), b[0], b[1], m.group(4))
    text = re.sub(r'\(place ("?XP\d+"?) ([-\d.]+) ([-\d.]+) (front|back)', rx, text)
    return text, st


def snap_dsn(text, tol_um=10.0):
    if os.environ.get('E399VIA') == '1':
        text, _vx = snap_via_xp(text, tol_um)
    pads, vias = _pads(text)
    keep = {n: [(p[0], p[1]) for p in ps] for n, ps in pads.items()}
    for n, vs in vias.items():
        keep.setdefault(n, []).extend((a, b) for a, b, _ in vs)
    text, tj = split_tjunctions(text, 25.0, keep)
    vm = re.search(r'\n    \(via ("[^"]+"|\S+)\)', text)
    vname = vm.group(1) if vm else None
    dm = re.search(r'(\d+(?:\.\d+)?):\d+', vname or "")
    vr = float(dm.group(1)) / 2 if dm else 0.0
    cm = re.search(r'\(clearance (\d+(?:\.\d+)?)\)', text)
    clr = float(cm.group(1)) if cm else 200.0
    allwires = []  # (net, layer, half width, [(x,y)...]) for the clearance test
    for m in re.finditer(r'\(wire \(path (\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ' + _NET, text):
        v = [float(a) for a in m.group(3).split()]
        allwires.append((m.group(4).strip('"'), m.group(1), float(m.group(2)) / 2, list(zip(v[0::2], v[1::2]))))
    seen = {}
    st = {"ends": 0, "moved": 0, "vias_added": 0, "dropped_wires": 0, "cut_points": 0, "tjunctions": tj}
    added = []  # (net, x, y)

    def via_fits(nn, x, y):
        if vname is None:
            return False
        for n2, ps in pads.items():
            if n2 == nn:
                continue
            for p in ps:
                dx, dy = max(abs(x - p[0]) - p[3], 0.0), max(abs(y - p[1]) - p[4], 0.0)
                if math.hypot(dx, dy) < vr + clr:
                    return False
        for n2, vs in vias.items():
            if n2 != nn and any(math.hypot(x - a, y - b) < 2 * vr + clr for a, b, _ in vs):
                return False
        if any(n2 != nn and math.hypot(x - a, y - b) < 2 * vr + clr for n2, a, b in added):
            return False
        for n2, ly, hw, pts in allwires:
            if n2 == nn:
                continue
            if any(_seg_d(x, y, pts[i], pts[i + 1]) < vr + hw + clr for i in range(len(pts) - 1)):
                return False
        return True


    def _rect_d(x, y, p):
        return math.hypot(max(abs(x - p[0]) - p[3], 0.0), max(abs(y - p[1]) - p[4], 0.0))

    fan_why = {}

    def fanout(nn, lay, w, x, y):
        """E394 step 3 (env PCB_E394_FANOUT=1): stub on the pad's own layer from the pad centre straight out of the pad row
        (away from the centroid of pads within 6 mm, along the pad's long axis) to the nearest point where a via fits.
        -> (layer, (vx, vy)) or None. Stub and the trunk's extension are checked sample by sample (50 um)."""
        mine = [p for p in pads.get(nn, []) if math.hypot(p[0] - x, p[1] - y) <= 1.0 and p[2]]
        if not mine or vname is None:
            return None
        pd = mine[0]
        slay = sorted(pd[2])[0]
        near = [q for ps in pads.values() for q in ps if math.hypot(q[0] - x, q[1] - y) <= 6000.0]
        if not near:
            return None
        cx, cy = sum(q[0] for q in near) / len(near), sum(q[1] for q in near) / len(near)
        ux, uy = (1.0, 0.0) if pd[3] >= pd[4] else (0.0, 1.0)
        if (x - cx) * ux + (y - cy) * uy < 0:
            ux, uy = -ux, -uy
        hw = float(w) / 2
        why = fan_why.setdefault((nn, round(x), round(y)), {})
        for k in range(1, 61):
            d = 50.0 * k
            vx, vy = x + ux * d, y + uy * d
            if d < pd[3] * abs(ux) + pd[4] * abs(uy):
                continue  # the via must sit beyond the pad end
            ok = via_fits(nn, vx, vy)
            if not ok:
                why["via"] = why.get("via", 0) + 1
            for j in range(0, k + 1):
                if not ok:
                    break
                sx, sy = x + ux * 50.0 * j, y + uy * 50.0 * j
                for n2, ps in pads.items():
                    if n2 != nn and any(_rect_d(sx, sy, q) < hw + clr and (not q[2] or slay in q[2] or lay in q[2]) for q in ps):
                        ok = False
                        why["pad"] = why.get("pad", 0) + 1
                        break
                if ok and (any(n2 != nn and math.hypot(sx - a, sy - b) < hw + vr + clr for n2, vs in vias.items() for a, b, _ in vs)
                           or any(n2 != nn and math.hypot(sx - a, sy - b) < hw + vr + clr for n2, a, b in added)):
                    ok = False
                    why["svia"] = why.get("svia", 0) + 1
                if ok:
                    for n2, ly2, hw2, pts in allwires:
                        if n2 != nn and ly2 in (slay, lay) and any(_seg_d(sx, sy, pts[i], pts[i + 1]) < hw + hw2 + clr for i in range(len(pts) - 1)):
                            ok = False
                            why["wire"] = why.get("wire", 0) + 1
                            break
            if ok:
                return slay, (vx, vy), None
        if os.environ.get("PCB_E394_DOGLEG") != "1":
            return None
        # dogleg: straight L along the pad axis, then a 45-degree bend of length t to either side
        def sample_ok(sx, sy):
            for n2, ps in pads.items():
                if n2 != nn and any(_rect_d(sx, sy, q) < hw + clr and (not q[2] or slay in q[2] or lay in q[2]) for q in ps):
                    return False
            if any(n2 != nn and math.hypot(sx - a, sy - b) < hw + vr + clr for n2, vs in vias.items() for a, b, _ in vs):
                return False
            if any(n2 != nn and math.hypot(sx - a, sy - b) < hw + vr + clr for n2, a, b in added):
                return False
            for n2, ly2, hw2, pts in allwires:
                if n2 != nn and ly2 in (slay, lay) and any(_seg_d(sx, sy, pts[i], pts[i + 1]) < hw + hw2 + clr for i in range(len(pts) - 1)):
                    return False
            return True
        padend = pd[3] * abs(ux) + pd[4] * abs(uy)
        nx_, ny_ = -uy, ux
        cands = []
        for L in range(0, 2001, 100):
            for t in range(300, 2001, 100):
                for sd in (1, -1):
                    cands.append((L + 1.414 * t, L, t, sd))
        cands.sort()
        for _, L, t, sd in cands:
            bx, by = x + ux * L, y + uy * L
            r = t / 1.414
            vx, vy = bx + ux * r + nx_ * sd * r, by + uy * r + ny_ * sd * r
            if L + r < padend:
                continue
            if not via_fits(nn, vx, vy):
                continue
            n1 = int(L // 50) + 1
            n2_ = int(t // 50) + 1
            pts_ = [(x + ux * L * i / n1, y + uy * L * i / n1) for i in range(n1 + 1)]
            pts_ += [(bx + (vx - bx) * i / n2_, by + (vy - by) * i / n2_) for i in range(1, n2_ + 1)]
            if all(sample_ok(a, b) for a, b in pts_):
                return slay, (vx, vy), ((bx, by) if L > 0 else None)
        return None

    def fix(m):
        pre, lay, w, pts, net, post = m.group(1), m.group(2), m.group(3), m.group(4), m.group(5), m.group(6)
        nn = net.strip('"')
        v = [float(a) for a in pts.split()]
        if len(v) < 4 or len(v) % 2:
            return m.group(0)
        centres = [(p[0], p[1]) for p in pads.get(nn, [])] + [(a, b) for a, b, _ in vias.get(nn, [])]
        sn = seen.setdefault(nn, [])
        for i in (0, len(v) - 2):
            st["ends"] += 1
            best = min(centres + sn, key=lambda c: math.hypot(c[0] - v[i], c[1] - v[i + 1]), default=None)
            if os.environ.get("E400PAD") == "1" and not (best is not None and math.hypot(best[0] - v[i], best[1] - v[i + 1]) <= tol_um):
                # E400 arm P: an end inside a same-net pad's radius moves onto the pad centre
                pc = [(math.hypot(p[0] - v[i], p[1] - v[i + 1]), p) for p in pads.get(nn, []) if p[3] and p[4]]
                pc = [(dd, p) for dd, p in pc if dd <= min(p[3], p[4])]
                if pc:
                    v[i], v[i + 1] = min(pc, key=lambda a: a[0])[1][:2]
                    st["moved"] += 1
                    st["pad_snap"] = st.get("pad_snap", 0) + 1
                    continue
            if best is not None and math.hypot(best[0] - v[i], best[1] - v[i + 1]) <= tol_um:
                if (v[i], v[i + 1]) != best:
                    st["moved"] += 1
                v[i], v[i + 1] = best
            else:
                sn.append((v[i], v[i + 1]))

        extra = ""

        def bad(i):  # end on a same-net pad without copper on this layer and no via there
            x, y = v[i], v[i + 1]
            if any(math.hypot(a - x, b - y) <= 1.0 for a, b, _ in vias.get(nn, [])) or \
                    any(n3 == nn and math.hypot(a - x, b - y) <= 1.0 for n3, a, b in added):
                return False
            return any(math.hypot(p[0] - x, p[1] - y) <= 1.0 and p[2] and lay not in p[2] for p in pads.get(nn, []))
        fan = os.environ.get("PCB_E394_FANOUT") == "1"
        for i in (len(v) - 2, 0):  # end first so the start index stays valid
            if fan and bad(i) and not via_fits(nn, v[i], v[i + 1]):
                r = fanout(nn, lay, w, v[i], v[i + 1])
                if r is None:
                    st["fanout_failed"] = st.get("fanout_failed", 0) + 1
                    continue
                slay, (vx, vy), bend = r
                added.append((nn, vx, vy))
                st["fanout"] = st.get("fanout", 0) + 1
                st.setdefault("stubs", []).append((nn, slay, v[i], v[i + 1], vx, vy, float(w)))
                if bend:
                    st["doglegs"] = st.get("doglegs", 0) + 1
                extra += "\n    (via %s %.1f %.1f (net %s)%s)" % (vname, vx, vy, net, post)
                extra += "\n    (wire (path %s %s  %.1f %.1f %s%.1f %.1f)(net %s)%s)" % (slay, w, v[i], v[i + 1], ("%.1f %.1f " % bend) if bend else "", vx, vy, net, post)
                if i == 0:
                    v = [vx, vy] + v
                else:
                    v = v + [vx, vy]
        for i in (0, len(v) - 2):
            if bad(i) and via_fits(nn, v[i], v[i + 1]):
                added.append((nn, v[i], v[i + 1]))
                st["vias_added"] += 1
                extra += "\n    (via %s %.1f %.1f (net %s)%s)" % (vname, v[i], v[i + 1], net, post)
        if bad(0) or bad(len(v) - 2):
            if len(v) == 4:
                st["dropped_wires"] += 1
                return extra
            if bad(len(v) - 2):
                v = v[:-2]
                st["cut_points"] += 1
            if bad(0):
                v = v[2:]
                st["cut_points"] += 1
            if len(v) < 4:
                st["dropped_wires"] += 1
                return extra
        d = v[:2]  # drop repeated points (a doubled stub snapped onto its pad becomes zero-length)
        for i in range(2, len(v), 2):
            if (v[i], v[i + 1]) != (d[-2], d[-1]):
                d += v[i:i + 2]
        if len(d) < len(v):
            st["zero_len"] = st.get("zero_len", 0) + 1
            v = d
            if len(v) < 4:
                return extra
        return pre + lay + " " + w + "  " + " ".join("%.1f" % a for a in v) + ")(net " + net + ")" + post + ")" + extra

    out = re.sub(r'(\(wire \(path )(\S+) ([\d.]+)\s+([-\d.\s]+?)\)\s*\(net ' + _NET + r'\)((?:\s*\(type \w+\))?)\)', fix, text)
    st['fan_why'] = {'%s@%d,%d' % k: v for k, v in fan_why.items()}
    return out, st
