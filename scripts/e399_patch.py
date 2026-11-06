import re
p='router/fr_keepout/snap_ends.py'
s=open(p).read()
fn='''
def snap_via_xp(text, tol_um=10.0):
    """E399 (env E399VIA=1): move a same-net via centre, or a clip boundary pin XPn (its placement), onto the nearest wire
    end of its net within tol_um, so the wire end meets it exactly. -> (text, {"vias": n, "xp": n})."""
    ends = {}
    for m in re.finditer(r'\\(wire \\(path (\\S+) ([\\d.]+)\\s+([-\\d.\\s]+?)\\)\\s*\\(net ' + _NET, text):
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
    text = re.sub(r'\\(via ("[^"]+"|\\S+)\\s+([-\\d.]+) ([-\\d.]+) \\(net ' + _NET + r'\\)', rv, text)
    xnet = {}
    for nm in re.finditer(r'\\n    \\(net ' + _NET + r'\\n\\s+\\(pins ([^)]*)\\)', text):
        for pin in nm.group(2).split():
            r, _, pn = pin.rpartition("-")
            if re.fullmatch(r'XP\\d+', r):
                xnet[r] = nm.group(1).strip('"')

    def rx(m):
        ref = m.group(1).strip('"')
        b = near(xnet.get(ref, ""), float(m.group(2)), float(m.group(3)))
        if not b:
            return m.group(0)
        st["xp"] += 1
        return "(place %s %.6f %.6f %s" % (m.group(1), b[0], b[1], m.group(4))
    text = re.sub(r'\\(place ("?XP\\d+"?) ([-\\d.]+) ([-\\d.]+) (front|back)', rx, text)
    return text, st

'''
s=s.replace("\ndef snap_dsn(", fn+"\ndef snap_dsn(",1)
s=s.replace("    pads, vias = _pads(text)\n    keep","    if os.environ.get('E399VIA') == '1':\n        text, _vx = snap_via_xp(text, tol_um)\n    pads, vias = _pads(text)\n    keep",1)
open(p,'w').write(s)

p='router/bundle_finish/finish.py'
s=open(p).read()
s=s.replace("        if Path(src).with_suffix(ext).exists():","        if Path(src).with_suffix(ext).exists() and Path(src).with_suffix(ext).resolve() != Path(dst).with_suffix(ext).resolve():",1)
open(p,'w').write(s)

p='scripts/window_clip.py'
s=open(p).read()
s=s.replace('''subprocess.run(["/usr/bin/python3", __file__, "run", short, "--only", str(wi)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)''','''ed = OUT / "err"; ed.mkdir(parents=True, exist_ok=True)
            with open(ed / f"{short}_w{wi}.err", "w") as ef:
                subprocess.run(["/usr/bin/python3", __file__, "run", short, "--only", str(wi)], stdout=subprocess.DEVNULL, stderr=ef)''',1)
open(p,'w').write(s)
