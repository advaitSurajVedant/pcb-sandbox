p = "router/fr_keepout/__main__.py"
s = open(p).read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)


rep("    t0 = time.monotonic()\n    snaps.reset()\n", "    t0 = time.monotonic()\n    if snaps._T0 is None:\n        snaps.reset()\n")
rep('                info["trim"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}\n    info["total_s"]',
    '                info["trim"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}\n        snaps.snap(out, "dangling")\n    info["total_s"]')
rep('            info["pour"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}\n    info["total_s"]',
    '            info["pour"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}\n        snaps.snap(out, "pour")\n    info["total_s"]')
rep("def _post_retry(info: dict, out, t0: float, budget_s: float) -> dict:\n",
    "def _post_retry(info: dict, out, t0: float, budget_s: float) -> dict:\n    r = _post_retry0(info, out, t0, budget_s)\n    if POST_RETRIES > 0:\n        snaps.snap(out, \"retry\")\n    return r\n\n\ndef _post_retry0(info: dict, out, t0: float, budget_s: float) -> dict:\n")
rep("        _retry(info, inp, out, t0, budget_s, seed, dur1)\n", '        _retry(info, inp, out, t0, budget_s, seed, dur1)\n        snaps.snap(out, "retry")\n')
open(p, "w").write(s)
print("ok")
