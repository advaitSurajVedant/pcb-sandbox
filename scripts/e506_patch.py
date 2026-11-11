import re
p='router/fr_keepout/rules.py'
s=open(p).read()
s=s.replace('def pad_clearance_items(tree, default_um: float, lmap: dict[str, str]) -> tuple[list[dict], dict]:',
 'def pad_clearance_items(tree, default_um: float, lmap: dict[str, str], min_excess_um: float = 0.0) -> tuple[list[dict], dict]:')
s=s.replace('if x is None or x * 1000 <= default_um + 1e-6:','if x is None or x * 1000 <= default_um + 1e-6 + min_excess_um:')
s+='''

def margin_dsn(text: str, margin_mm: float) -> str:
    """E506 (a): add margin_mm to every clearance value in the DSN rules (um units)."""
    m = margin_mm * 1000
    return re.sub(r"\\(clearance\\s+([\\d.]+)", lambda c: f"(clearance {_fmt(round(float(c.group(1)) + m, 3))}", text)


def scoped_pad_rules(text: str, tree, excess_mm: float = 0.3) -> tuple[str, dict]:
    """E506 (b): pad-local clearance as keepout rings, only unnetted pads whose own clearance beats the DSN default
    by more than excess_mm (P8000 slots 4.25 mm, ExG 0.77 mm pads). Everything else in the DSN stays."""
    from router.fr_keepout import keepout
    lmap = keepout.layer_map(keepout.dsn_copper_layers(text))
    items, info = pad_clearance_items(tree, default_clearance_um(text), lmap, excess_mm * 1000)
    return (keepout.patch_dsn(text, items) if items else text), info
'''
open(p,'w').write(s)
p='router/fr_keepout/__main__.py'
s=open(p).read()
a='    text, info["board_rules"] = board_rules.apply_board_rules(text, sexpr.parse_file(inp), minima)\n'
b=a+'''    if os.environ.get("PCB_E506_PAD") == "1":  # E506 (default off): scoped pad-local clearance rings
        text, info["e506_pad"] = board_rules.scoped_pad_rules(text, sexpr.parse_file(inp))
    if os.environ.get("PCB_E506_MARGIN"):  # E506 (default off): mm added to every DSN clearance
        text = board_rules.margin_dsn(text, float(os.environ["PCB_E506_MARGIN"]))
        info["e506_margin_mm"] = float(os.environ["PCB_E506_MARGIN"])
'''
assert a in s
open(p,'w').write(s.replace(a,b,1))
