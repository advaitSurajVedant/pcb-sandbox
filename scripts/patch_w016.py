from pathlib import Path

p = Path("router/fr_keepout/__main__.py")
s = p.read_text()
s = s.replace('''    if not detour.ENABLED:
        return _route_all(inp, out, budget_s, seed)
    t0 = time.monotonic()
''', '''    if detour.RETRY:
        return _route_detour_retry(inp, out, budget_s, seed)
    if not detour.ENABLED:
        return _route_all(inp, out, budget_s, seed)
    t0 = time.monotonic()
''', 1)
s = s.replace('''def _route_all(inp, out, budget_s''', '''def _route_detour_retry(inp, out, budget_s: float, seed: int = 0) -> dict:
    """pcb-w016 (v48): v40's route unchanged; only if it ends with opens on a net the detour plan names, one
    whole-board retry from the reserved-corridor input in the time left; kept only with fewer opens."""
    t0 = time.monotonic()
    info = _route_all(inp, out, budget_s, seed)

    def log(m):
        print("detour_retry: " + m, file=sys.stderr, flush=True)

    try:
        out = Path(out)
        if not out.exists():
            log("skipped no output")
            return info
        first = pour._score(out, Path(inp))[0]
        if not first:
            log("skipped clean")
            return info
        left = budget_s - (time.monotonic() - t0)
        if left < 150.0:
            log("skipped no time (left %d s)" % left)
            return info
        work = out.resolve().parent / "detour-work"
        inp2, items = detour.make_plan(inp, work)
        names = {it["net"] for it in items}
        if not items or not (names & set(pour.open_nets(first))):
            log("skipped no planned open net")
            return info
        o2 = work / "retry" / out.name
        o2.parent.mkdir(parents=True, exist_ok=True)
        end = t0 + budget_s - 30.0
        left = end - time.monotonic()
        _route_all(inp2, o2, left - detour.RESERVE_S, seed)
        detour.finish(o2, inp, items, work, end)
        second = pour._score(o2, Path(inp))
        if len(second[0]) < len(first):
            out.write_text(o2.read_text())
            log("kept retry opens %d -> %d" % (len(first), len(second[0])))
            info["detour_retry"] = [len(first), len(second[0])]
        else:
            log("kept first opens %d, retry %d" % (len(first), len(second[0])))
    except Exception as e:  # optional pass: never lose the first route
        log("error %s: %s" % (type(e).__name__, str(e)[:120]))
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


def _route_all(inp, out, budget_s''', 1)
s = s.replace('''    if "--detour-pour" in a:''', '''    if "--detour-retry" in a:  # pcb-w016 (v48)
        a.remove("--detour-retry")
        detour.RETRY = True
    if "--detour-pour" in a:''', 1)
p.write_text(s)
d = Path("router/fr_keepout/detour.py")
t = d.read_text().replace("ENABLED = False  # `--detour-pour`\n", "ENABLED = False  # `--detour-pour`\nRETRY = False  # `--detour-retry` (pcb-w016, v48): the plan runs only as a retry after opens\n", 1)
d.write_text(t)
