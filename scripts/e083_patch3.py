from pathlib import Path
p = Path("router/finish/grouped_vias.py")
s = p.read_text()
old = '    nl = len(b["layers"])\n    idx = {n: i for i, n in enumerate(b["nets"])}'
new = '''    rules = dict(rules)
    rules["clearance"] = effective_clearance(routed, inp, rules["clearance"])
    nl = len(b["layers"])
    idx = {n: i for i, n in enumerate(b["nets"])}'''
assert old in s
s = s.replace(old, new)
old2 = "def run(routed, inp, out, arm"
fn = '''def effective_clearance(routed, inp, base):
    """The gap the finisher keeps: the largest of the autopsy's, the net class's (.kicad_pro beside the board) and the
    board's pad_to_mask_clearance (a track inside another net's mask opening is a solder_mask_bridge error)."""
    c = float(base)
    try:
        pro = Path(routed).with_suffix(".kicad_pro")
        if pro.exists():
            for cl in json.loads(pro.read_text()).get("net_settings", {}).get("classes", []):
                c = max(c, float(cl.get("clearance") or 0))
    except (OSError, ValueError):
        pass
    m = re.search(r"\\(pad_to_mask_clearance ([\\d.]+)\\)", Path(inp).read_text(errors="replace"))
    if m:
        c = max(c, float(m.group(1)))
    return c


'''
s = s.replace(old2, fn + old2, 1)
p.write_text(s)
