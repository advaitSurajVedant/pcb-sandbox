p = "router/core/ribbons.py"
L = open(p).read().split("\n")
i0 = next(i for i, l in enumerate(L) if "# leave each pin row at a right angle" in l)
i1 = next(i for i, l in enumerate(L) if l.strip() == "pts = clean(raw)")
new = '''    # leave each pin row at a right angle: first and last leg run outward from the row, not along it
    raw = escape(raw, ea)
    raw = escape(raw[::-1], eb)[::-1]'''.split("\n")
L[i0:i1] = new
s = "\n".join(L)
s = s.replace("def lay_bundle(", '''def escape(raw, ends):
    """raw[0] = centre of the pins: put a tip ESC mm straight out of the pin row, drop path points behind the tip"""
    c0 = raw[0]
    if len(ends) < 2 or len(raw) < 3:
        return raw
    sxx = sum((e[0] - c0[0]) ** 2 for e in ends)
    syy = sum((e[1] - c0[1]) ** 2 for e in ends)
    sxy = sum((e[0] - c0[0]) * (e[1] - c0[1]) for e in ends)
    th = 0.5 * math.atan2(2 * sxy, sxx - syy)
    e_ = (-math.sin(th), math.cos(th))
    far = raw[min(3, len(raw) - 1)]
    if (far[0] - c0[0]) * e_[0] + (far[1] - c0[1]) * e_[1] < 0:
        e_ = (-e_[0], -e_[1])
    tip = (c0[0] + e_[0] * ESC, c0[1] + e_[1] * ESC)
    rest = raw[1:]
    while len(rest) > 1 and (rest[0][0] - c0[0]) * e_[0] + (rest[0][1] - c0[1]) * e_[1] < ESC + 0.2:
        rest = rest[1:]
    return [c0, tip] + rest


def lay_bundle(''', 1)
open(p, "w").write(s)
