import re
p='router/place/pcb_ops.py'
s=open(p).read()
s=s.replace('''def pads(fp):
    return [[p.GetNetname(), p.GetPosition().x / MM, p.GetPosition().y / MM] for p in fp.Pads() if p.GetNetname()]
''','''def pads(fp):
    return [[p.GetNetname(), p.GetPosition().x / MM, p.GetPosition().y / MM] for p in fp.Pads() if p.GetNetname()]

def pks(fp):
    """'ref|num|x|y' (footprint frame, um) of the pads that pads(fp) lists, same order (pcb-80j5)."""
    out = []
    for p in fp.Pads():
        if p.GetNetname():
            r = p.GetFPRelativePosition()
            out.append("%s|%s|%d|%d" % (fp.GetReference(), p.GetNumber(), int(round(r.x / 1e3)), int(round(r.y / 1e3))))
    return out
''',1)
s=s.replace('''NL = len(args) > 2 and args[2] == "nl" and op == "dump"''','''NL = len(args) > 2 and args[2] == "nl" and op == "dump"
PK = "pk" in args and op == "dump"''',1)
s=s.replace('''        parts.append(d)
    res = {"ok"''','''        if PK:
            d["pk"] = pks(fp)
        parts.append(d)
    res = {"ok"''',1)
s=s.replace('''def dump(board: str | Path, fixed_json: str | Path, netless: bool = False) -> dict:''','''def dump(board: str | Path, fixed_json: str | Path, netless: bool = False, pad_keys: bool = False) -> dict:''',1)
s=s.replace('''    res = _run("dump", board, fixed_json, *(["nl"] if netless else []))''','''    res = _run("dump", board, fixed_json, *(["nl"] if netless else []), *(["pk"] if pad_keys else []))''',1)
open(p,'w').write(s)
