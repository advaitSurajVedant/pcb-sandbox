p = "router/fr_keepout/trunk_fix.py"
s = open(p).read()
s = s.replace('''    if os.environ.get("E322_TRUNKS"):
        return os.environ["E322_TRUNKS"]
    if os.environ.get("PCB_E329") != "1":
        return None
''', '''    if os.environ.get("E322_TRUNKS"):
        return os.environ["E322_TRUNKS"]
    if os.environ.get("PCB_E329") != "1":
        return None
    if os.environ.get("PCB_E383") == "1":  # E383 (default off): stored plan + via rows for buses whose layer is blocked
        base = _stored(pcb, work, budget_s)
        from router.fr_keepout import via_row
        import tempfile
        os.environ.setdefault("E329_TRUNK_TYPE", "normal")
        return via_row.augment(pcb, base, work if work is not None else tempfile.mkdtemp(prefix="e383-"))
    return _stored(pcb, work, budget_s)


def _stored(pcb, work, budget_s):
    import os
    from pathlib import Path
''', 1)
s = s.replace('''    for e in kept["segments"]:
        tok = toks.get(e["net"])''', '''    for e in kept.get("vias", []):  # E383: planned via rows, movable like the trunks
        tok = toks.get(e["net"])
        if not tok:
            miss += 1
            continue
        from router.fr_keepout import lane_ribbon
        out.append("    (via %s %s %s (net %s)%s)" % (lane_ribbon._via_name(text, e["dia"]), um(e["x"]), um(-e["y"]), tok, tys))
    nv = len(out)
    for e in kept["segments"]:
        tok = toks.get(e["net"])''', 1)
s = s.replace('dict(wires=len(out), no_net_token=miss)', 'dict(wires=len(out) - nv, vias=nv, no_net_token=miss)')
open(p, "w").write(s)
