p = "router/fr_keepout/__main__.py"
s = open(p).read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)


rep("from router.fr_keepout import bundle_step,", "from router.fr_keepout import snaps, bundle_step,")
rep('        info["output"] = "routed"\n', '        info["output"] = "routed"\n        snaps.snap(out, "import")\n')
rep('            nothing = (info.get("fr_final"', '            snaps.snap(out, "legalize")\n            nothing = (info.get("fr_final"')
rep('            if budget_s - (time.monotonic() - t0) >= STUB_MIN_S:\n                info["stub"]',
    '            snaps.snap(out, "reroute")\n            if budget_s - (time.monotonic() - t0) >= STUB_MIN_S:\n                info["stub"]')
rep("            if STITCH and budget_s", '            snaps.snap(out, "stub")\n            if STITCH and budget_s')
rep("            if FALLBACK and budget_s - (time.monotonic() - t0) >= fallback.MIN_S",
    '            snaps.snap(out, "stitch")\n            if FALLBACK and budget_s - (time.monotonic() - t0) >= fallback.MIN_S')
rep("            if repair.ENABLED:  # v26", '            snaps.snap(out, "fallback")\n            if repair.ENABLED:  # v26')
rep("            if bundle_ripup.ENABLED:  # pcb-15lw", '            snaps.snap(out, "fr-ripup")\n            if bundle_ripup.ENABLED:  # pcb-15lw')
rep("def _route(inp, out, budget_s: float, seed: int = 0) -> dict:\n    t0 = time.monotonic()\n",
    "def _route(inp, out, budget_s: float, seed: int = 0) -> dict:\n    t0 = time.monotonic()\n    snaps.reset()\n")
open(p, "w").write(s)
print("ok")
