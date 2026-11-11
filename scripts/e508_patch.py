p = 'router/fr_keepout/__main__.py'
s = open(p).read()
k = '    if os.environ.get("PCB_E506_PAD") == "1":  # E506'
add = '''    if os.environ.get("PCB_E508") == "1":  # E508 (default off): E506 arm B (rings + 0.005 mm margin) only when the board's own ring check fires
        text, info["e508"] = board_rules.e508_scoped(text, sexpr.parse_file(inp))
'''
assert k in s and "PCB_E508" not in s
open(p, 'w').write(s.replace(k, add + k, 1))
p = 'router/fr_keepout/rules.py'
s = open(p).read()
s += '''

def e508_scoped(text: str, tree, margin_mm: float = 0.005, excess_mm: float = 0.3) -> tuple[str, dict]:
    """E508: E506 arm B (pad rings + margin) only where the ring check fires (some pad's own clearance beats the DSN
    default by > excess_mm); else the DSN is returned unchanged (byte-identical to plain). Decided from the board itself."""
    new, info = scoped_pad_rules(text, tree, excess_mm)
    n = info.get("pads_with_local_clearance", 0)
    if not n:
        return text, {"fired": False, "pads_with_local_clearance": 0}
    return margin_dsn(new, margin_mm), {"fired": True, "margin_mm": margin_mm, **info}
'''
open(p, 'w').write(s)
