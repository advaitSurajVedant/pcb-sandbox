from pathlib import Path
p = Path("router/fr_keepout/__main__.py")
t = p.read_text()
t = t.replace("from router.fr_keepout import bundle_ripup, fallback, keepout, legalize, repair, reroute, stitch, stub",
              "from router.fr_keepout import bundle_ripup, fallback, keepout, legalize, pour, repair, reroute, stitch, stub", 1)
old = '''    t0 = time.monotonic()
    if FINISH_S <= 0 or budget_s <= FINISH_S + 60:
        info = _route(inp, out, budget_s - (DANGLING_RESERVE_S if DANGLING_CLEAN else 0.0), seed)
        return _dangling(info, inp, out, t0, budget_s) if DANGLING_CLEAN else info
'''
new = '''    t0 = time.monotonic()
    if pour.ENABLED:  # pcb-s3wl (v38): opt-in power pour after the stub cleanup, in its own reserve
        info = _route_main(inp, out, budget_s - pour.RESERVE_S, seed, t0)
        return _pour(info, inp, out, t0, budget_s)
    return _route_main(inp, out, budget_s, seed, t0)


def _pour(info: dict, inp, out, t0: float, budget_s: float) -> dict:
    if Path(out).exists():
        try:
            rules = Path(out).resolve().parent / "fr-work" / "input.kicad_pcb"
            info["pour"] = pour.power_pour(out, rules if rules.exists() else inp, t0 + budget_s - 3.0)
            print("power-pour: %s" % json.dumps(info["pour"]), file=sys.stderr, flush=True)
        except Exception as e:  # optional pass: never lose the routed board to it
            info["pour"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


def _route_main(inp, out, budget_s: float, seed: int, t0: float) -> dict:
    if FINISH_S <= 0 or budget_s <= FINISH_S + 60:
        info = _route(inp, out, budget_s - (DANGLING_RESERVE_S if DANGLING_CLEAN else 0.0), seed)
        return _dangling(info, inp, out, t0, budget_s) if DANGLING_CLEAN else info
'''
assert old in t
t = t.replace(old, new, 1)
old2 = '    if "--dangling-clean" in a:  # pcb-bcw0 step 6\n'
new2 = '    if "--power-pour" in a:  # pcb-s3wl (v38)\n        a.remove("--power-pour")\n        pour.ENABLED = True\n'
assert old2 in t
t = t.replace(old2, new2 + old2, 1)
p.write_text(t)
