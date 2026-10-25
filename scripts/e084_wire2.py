p = "router/fr_keepout/__main__.py"
s = open(p).read()
a = 'info["fallback"] = fallback.fallback(out, work / "input.kicad_pcb", t0 + budget_s - FALLBACK_MARGIN_S)\n                except Exception as e:  # optional pass: never lose the routed board to it\n                    info["fallback"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}\n                info["fallback_s"]'
assert s.count(a) == 1
b = a.replace('t0 + budget_s - FALLBACK_MARGIN_S)', '_fb_deadline(t0, budget_s))', 1)
s = s.replace(a, b)
d = "def _route_main("
s = s.replace(d, '''def _fb_deadline(t0: float, budget_s: float) -> float:
    """The grid fallback's end. With --learned-vias (E084) the fallback gets the first half of the window v40 leaves
    and the via finisher the second half (the evidence: the finisher closed 170 via opens in a v40-sized window)."""
    end = t0 + budget_s - FALLBACK_MARGIN_S
    return end - 0.5 * (end - time.monotonic()) if LEARNED_VIAS else end


''' + d, 1)
open(p, "w").write(s)
