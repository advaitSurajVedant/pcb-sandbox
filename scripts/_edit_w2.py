from pathlib import Path
p = Path("router/fr_keepout/fallback.py")
s = p.read_text()
s = s.replace('def fallback(out, input_board, deadline: float) -> dict:\n    """Edit `out` in place. `deadline` is a time.monotonic() limit. Returns info."""',
 'def _by_order(todo: list, net_order) -> list:\n    """pcb-15lw: connections of the nets in `net_order` first, in that net order (stable); None = unchanged."""\n    if not net_order:\n        return todo\n    rank = {n: i for i, n in enumerate(net_order)}\n    return sorted(todo, key=lambda t: rank.get(t[0], len(rank)))\n\n\ndef fallback(out, input_board, deadline: float, net_order=None) -> dict:\n    """Edit `out` in place. `deadline` is a time.monotonic() limit. Returns info. net_order (pcb-15lw): nets routed first."""',1)
s = s.replace('    seen: set = set()\n    cand = work / (out.stem + "-gridfb.kicad_pcb")', '    todo = _by_order(todo, net_order)\n    seen: set = set()\n    cand = work / (out.stem + "-gridfb.kicad_pcb")',1)
s = s.replace('    def _ordered(report):\n        if not bdata:\n            return connections(report)', '    def _ordered(report):\n        if net_order:\n            return _by_order(connections(report), net_order)\n        if not bdata:\n            return connections(report)',1)
p.write_text(s)
m = Path("router/fr_keepout/__main__.py")
t = m.read_text()
t = t.replace("from router.fr_keepout import fallback, keepout,", "from router.fr_keepout import bundle_ripup, fallback, keepout,",1)
t = t.replace('''        else:
            info["legalize"] = "skipped (time)"''', '''            if bundle_ripup.ENABLED:  # pcb-15lw (grouping-model-v1), default off
                try:
                    from router.fr_keepout import bundles as _b
                    info["bundle_ripup"] = bundle_ripup.bundle_ripup(
                        out, work / "input.kicad_pcb", work, t0 + budget_s - FALLBACK_MARGIN_S,
                        _b.compute_sub(inp) if budget_s - (time.monotonic() - t0) > bundle_ripup.MIN_S + 25 else None)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["bundle_ripup"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
        else:
            info["legalize"] = "skipped (time)"''',1)
t = t.replace('''    if "--fr-staged" in a:''', '''    if "--bundle-ripup" in a:  # pcb-15lw
        a.remove("--bundle-ripup")
        bundle_ripup.ENABLED = True
    if "--fr-staged" in a:''',1)
m.write_text(t)
