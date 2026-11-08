"""One-off: apply the E453 s2 edits (lead may start at the ribbon end; reason counts) to lanes.py and e453_s1.py."""
p = 'router/fr_keepout/lanes.py'
s = open(p).read()
old = """    pre = [pt for k, pt in enumerate(poly) if k <= i and ls(pt) < ls(cin) - 1e-6]
    post = [pt for k, pt in enumerate(poly) if k > i and ls(pt) > ls(cout) + 1e-6]
    if not pre or not post:
        return None, None
    return pre + [cin, pin, pout, cout] + post"""
new = """    pre = [pt for k, pt in enumerate(poly) if k <= i and ls(pt) < ls(cin) - 1e-6]
    post = [pt for k, pt in enumerate(poly) if k > i and ls(pt) > ls(cout) + 1e-6]
    if E453_LEAD0:   # the lead may start at the ribbon's own end (cin/cout on the straight extension of the end segment)
        if not pre and i == 0:
            pre = [cin]
            E453_WHY["lead_from_start"] = E453_WHY.get("lead_from_start", 0) + 1
        if not post and i == len(poly) - 2:
            post = [cout]
            E453_WHY["lead_to_end"] = E453_WHY.get("lead_to_end", 0) + 1
    if not pre or not post:
        k = ("no_pre_end_seg" if i == 0 else "no_pre_mid") if not pre else ("no_post_end_seg" if i == len(poly) - 2 else "no_post_mid")
        E453_WHY[k] = E453_WHY.get(k, 0) + 1
        return None, None
    return pre + [cin, pin, pout, cout] + post"""
assert old in s
s = s.replace(old, new)
s = s.replace("E453_MARGIN = 0.3", "E453_LEAD0 = os.environ.get(\"PCB_E453_LEAD0\", \"1\") == \"1\"  # lead may start at the ribbon end\nE453_WHY = {}\nE453_MARGIN = 0.3", 1)
open(p, 'w').write(s)
p = 'scripts/e453_s1.py'
s = open(p).read()
s = s.replace("json.dump(dict(summary=summ, rows=rows)", "summ['e453_why'] = dict(L.E453_WHY)\njson.dump(dict(summary=summ, rows=rows)")
open(p, 'w').write(s)
