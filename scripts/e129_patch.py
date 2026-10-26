p = 'router/fr_keepout/lanes.py'
s = open(p).read()
old = """            if v:
                if pv_ix is not None:
                    _undo(ck, d, padvias, mk)
                st["dropped_clear"] += 1"""
new = """            if v:
                if os.environ.get("PCB_E129_DUMP"):
                    from router.bundle_core import e129_dump
                    e129_dump.dump("ribbon", cid, ck, poly, layer, net, ex)
                if pv_ix is not None:
                    _undo(ck, d, padvias, mk)
                st["dropped_clear"] += 1"""
assert old in s
s = s.replace(old, new)
old2 = "    ck = Checker(d)\n    pitch = ck.w + ck.c\n    lanes = []"
assert old2 in s
s = s.replace(old2, "    ck = Checker(d)\n    ck.dref = d\n    pitch = ck.w + ck.c\n    lanes = []")
if "\nimport os" not in s:
    s = s.replace("import math", "import math\nimport os", 1)
open(p, 'w').write(s)
p = 'router/bundle_core/stubs.py'
s = open(p).read()
old = """        if t is None:
            ix_holder["fail_tail"]"""
assert old in s
s = s.replace(old, """        if t is None:
            if os.environ.get("PCB_E129_DUMP"):
                from router.bundle_core import e129_dump
                e129_dump.dump("tail", None, ck, [b, poly[-1]], layer, net, ex)
            ix_holder["fail_tail"]""")
if "\nimport os" not in s:
    s = s.replace("import math", "import math\nimport os", 1)
open(p, 'w').write(s)
