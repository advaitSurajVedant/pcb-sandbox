import re
p='router/fr_keepout/e204_vias.py'
s=open(p).read()
old_start=s.index('def _legal')
old_end=s.index('def build')
new='''def _rect_dist(px, py, w, h, rot, x, y):
    """Distance from point (x, y) to an axis-aligned pad rectangle (rot 90/270 swaps w and h; other angles use the bounding circle)."""
    r = rot % 180
    if r not in (0, 90):
        return max(0.0, math.hypot(x - px, y - py) - math.hypot(w, h) / 2)
    if r == 90:
        w, h = h, w
    dx, dy = max(abs(x - px) - w / 2, 0.0), max(abs(y - py) - h / 2, 0.0)
    return math.hypot(dx, dy)


def _legal(x, y, r, net, pads, nets, placed, clr, bbox, edge):
    if not (bbox[0] + edge + r <= x <= bbox[2] - edge - r and bbox[1] + edge + r <= y <= bbox[3] - edge - r):
        return False
    for p in pads:
        if nets[p[7]] != net and _rect_dist(p[0], p[1], p[2], p[3], p[4], x, y) < r + clr:
            return False
    return all(math.hypot(px - x, py - y) >= r + pr + clr for px, py, pr in placed)


def _pro_min(path):
    """(min through-hole drill, min via diameter) from the board's .kicad_pro design rules."""
    try:
        r = json.loads(Path(path).read_text())["board"]["design_settings"]["rules"]
        return float(r.get("min_through_hole_diameter", 0)), float(r.get("min_via_diameter", 0))
    except Exception:  # noqa: BLE001
        return 0.0, 0.0


'''
s=s[:old_start]+new+s[old_end:]
s=s.replace('''    clr = float(aut["rules"]["clearance"])''','''    clr = max(float(aut["rules"]["clearance"]), 0.25) + 0.02  # the board's hole clearance 0.25 is the larger rule
    mind, minv = _pro_min(work / "input.kicad_pro")''')
s=s.replace('''    for x, y, sz, dr, net in offered:
        if net not in ids:
            continue
        nx, ny = x, y
''','''    dropped = 0
    for x, y, sz, dr, net in offered:
        if net not in ids:
            continue
        dr = max(dr, mind)
        sz = max(sz, minv, dr + 0.26)
        nx, ny = x, y
        if arm == "oracle" and not _legal(x, y, sz / 2, net, inb["pads"], inb["nets"], placed, clr, bb, edge):
            dropped += 1  # the designer's own spot breaks the board's rules against the input pads: not offered
            continue
''')
s=s.replace('''            moved.append(round(math.hypot(nx - x, ny - y), 2) if ok else None)''','''            if not ok:
                dropped += 1
                continue
            moved.append(round(math.hypot(nx - x, ny - y), 2))''')
s=s.replace('stayed=len(moved) - len(good),','dropped_illegal=dropped,')
open(p,'w').write(s)
