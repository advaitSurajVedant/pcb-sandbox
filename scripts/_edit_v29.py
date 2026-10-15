from pathlib import Path
p = Path("router/fr_keepout/repair.py")
s = p.read_text()
s = s.replace("MIN_S = 45.0\n", "FR_RIPUP = False  # v29 (pcb-gq13): rip-up, then Freerouting re-routes the region (`--fr-ripup`)\nMIN_S = 45.0\n", 1)
p.write_text(s)
p = Path("router/fr_keepout/__main__.py")
s = p.read_text()
blk = '''            if repair.FR_RIPUP:  # v29 (pcb-gq13), default off
                try:
                    from eval import metrics as _m
                    from router.fr_keepout import ripup as _rip

                    def _key(p):
                        t = _m.tiers(inp, p)
                        rj = t["detail"].get("required_joins") or {}
                        return (t["T1_shorts"] or 0, (rj.get("suite_nets") or 0) - (rj.get("made") or 0),
                                t["T3_drc_errors"] or 0)
                    info["fr_ripup"] = _rip.ripup_fr(out, work / "input.kicad_pcb", work,
                                                     t0 + budget_s - FALLBACK_MARGIN_S, _key, NO_FANOUT)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["fr_ripup"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
'''
a = "        else:\n            info[\"legalize\"] = \"skipped (time)\""
assert a in s
s = s.replace(a, blk + a, 1)
s = s.replace('    if "--fanout" in a:', '    if "--fr-ripup" in a:\n        a.remove("--fr-ripup")\n        repair.FR_RIPUP = True\n    if "--fanout" in a:', 1)
p.write_text(s)
