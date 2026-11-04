from pathlib import Path
p = Path("router/fr_keepout/lane_ribbon_lay.py")
s = p.read_text()
s = s.replace('''E343 = __import__("os").environ.get("E343_PADFIX", "") == "1"''', '''E346P = __import__("os").environ.get("E346_PLAN", "") == "1"   # E346 arm P: plan = every bundle pin pair (tree nets once per pair), designer path replayed on short groups too
E343 = __import__("os").environ.get("E343_PADFIX", "") == "1"''', 1)
old = '''            if p is None or q is None or p.GetNetCode() != q.GetNetCode() or p.GetNetCode() in seen:
                continue
            seen.add(p.GetNetCode()); uw.append((ne, fe, p, q))'''
new = '''            if p is None or q is None or p.GetNetCode() != q.GetNetCode():
                continue
            key_ = (p.GetNetCode(), id(p), id(q)) if E346P else p.GetNetCode()
            if key_ in seen or (E346P and (p.GetNetCode(), id(q), id(p)) in seen):
                continue
            seen.add(key_); uw.append((ne, fe, p, q))'''
assert old in s; s = s.replace(old, new, 1)
old = "        if n < 2:\n            rec.update(laid=False, why=\"few\")"
assert old in s; s = s.replace(old, "        if n < (1 if E346P else 2):\n            rec.update(laid=False, why=\"few\")", 1)
old = "            direct = True\n        skip ="
assert old in s; s = s.replace(old, "            direct = not (E346P and E340_ARM)\n        skip =", 1)
p.write_text(s)
