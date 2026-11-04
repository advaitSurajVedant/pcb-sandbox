from pathlib import Path
p = Path("router/fr_keepout/trunk_fix.py")
t = p.read_text()
t = t.replace('''def apply(text, kept):''', '''def board_key(pcb):
    """E329: 16 hex of sha1 over the sorted (reference, x, y) of every footprint: the same for a board and its prepared input."""
    import hashlib
    import re
    s = open(pcb, encoding="utf-8", errors="replace").read()
    items = []
    for ch in re.split(r"\\n\\s*\\(footprint ", s)[1:]:
        m = re.search(r"\\(at ([-\\d.]+) ([-\\d.]+)", ch)
        r = re.search(r'\\(property "Reference" "([^"]*)"', ch) or re.search(r'\\(fp_text reference "?([^"\\s)]*)', ch)
        if m and r:
            items.append("%s|%s|%s" % (r.group(1), m.group(1), m.group(2)))
    return hashlib.sha1("\\n".join(sorted(items)).encode()).hexdigest()[:16]


def plan_for(pcb):
    """Path of the trunk plan for this board or None. E322_TRUNKS (explicit file) wins; else PCB_E329=1 looks up
    data/trunks/<board_key>.json in the repo (its "board_key" must match) and makes the wires movable (E329_TRUNK_TYPE normal)."""
    import os
    from pathlib import Path
    if os.environ.get("E322_TRUNKS"):
        return os.environ["E322_TRUNKS"]
    if os.environ.get("PCB_E329") != "1":
        return None
    root = Path(__file__).resolve().parents[2]
    d = os.environ.get("E329_PLAN_DIR") or str(root / "data/trunks")
    f = Path(d) / (board_key(pcb) + ".json")
    if not f.exists() or json.loads(f.read_text()).get("board_key") != f.stem:
        return None
    os.environ.setdefault("E329_TRUNK_TYPE", "normal")
    return str(f)


def apply(text, kept):''',1)
p.write_text(t)
m = Path("router/fr_keepout/__main__.py")
s = m.read_text()
a = '''    if os.environ.get("E322_TRUNKS"):  # E322 s3 (default off): per-wire trunk copper goes in the DSN as fixed wire, back on the board after import
        from router.fr_keepout import trunk_fix
        text, info["trunks"] = trunk_fix.apply(text, json.loads(Path(os.environ["E322_TRUNKS"]).read_text()))'''
b = '''    if os.environ.get("E322_TRUNKS") or os.environ.get("PCB_E329") == "1":  # E322 s3 (default off): per-wire trunk copper goes in the DSN as fixed wire, back on the board after import; E329: plan looked up per board in data/trunks, movable
        from router.fr_keepout import trunk_fix
        _tpl = trunk_fix.plan_for(inp)
        if _tpl:
            text, info["trunks"] = trunk_fix.apply(text, json.loads(Path(_tpl).read_text()))
        else:
            info["trunks"] = "no plan for this board"'''
assert a in s
m.write_text(s.replace(a, b))
