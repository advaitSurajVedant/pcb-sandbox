"""One-off: apply the E524 trigger patch to router/fr_keepout/__main__.py (idempotent)."""
p = 'router/fr_keepout/__main__.py'
s = open(p).read()
if 'MarginRestart' in s:
    raise SystemExit('already patched')
A = '''def route(inp, out, budget_s: float, seed: int = 0) -> dict:
    """v40's route;'''
B = '''class MarginRestart(BaseException):
    """E524: raised from _route when the plain pass's legalize deleted >= PCB_MARGIN_TRIGGER wires (BaseException: no broad `except Exception` swallows it)."""


_TRIG: dict = {}   # E524: per-board record, filled in _route after legalize, attached to the result by route()


def margin_trigger_fires(deleted: int, restarted: bool, env=None) -> bool:
    """E524: True when PCB_MARGIN_TRIGGER=<T> is set, this is the plain pass, and legalize deleted >= T wires."""
    v = (os.environ if env is None else env).get("PCB_MARGIN_TRIGGER", "")
    return bool(v) and not restarted and int(deleted) >= int(float(v))


def route(inp, out, budget_s: float, seed: int = 0) -> dict:
    """E524 wrapper (flag PCB_MARGIN_TRIGGER=<T>, default off = _route_plain unchanged): plain pass; if its legalize deletes
    >= T wires, abandon it and restart the whole board with margin 0.005 mm + pad rings (E506 arm B) in the budget left."""
    if not os.environ.get("PCB_MARGIN_TRIGGER"):
        return _route_plain(inp, out, budget_s, seed)
    t0 = time.monotonic()
    _TRIG.clear()
    try:
        info = _route_plain(inp, out, budget_s, seed)
        info["margin_trigger"] = {**_TRIG, "fired": False}
        return info
    except MarginRestart:
        rec = {**_TRIG, "fired": True, "elapsed_at_trigger": round(time.monotonic() - t0, 1)}
    left = budget_s - (time.monotonic() - t0)
    rec["remaining_s"] = round(left, 1)
    print("e524: legalize deleted %s >= %s at %.0f s; restart with margin+rings, %.0f s left" % (rec.get("deletions"), os.environ["PCB_MARGIN_TRIGGER"], rec["elapsed_at_trigger"], left), file=sys.stderr, flush=True)
    legalize.LOCKED.clear()
    legalize.LOCKED_VIAS.clear()
    for k in ("PCB_E508", "PCB_E513"):   # arm B is explicit; the scoped check must not add rings a second time
        os.environ.pop(k, None)
    os.environ["PCB_E506_MARGIN"] = "0.005"
    os.environ["PCB_E506_PAD"] = "1"
    os.environ["PCB_MARGIN_RESTARTED"] = "1"
    info = _route_plain(inp, out, left, seed)
    rec["restart_finished_in_budget"] = (time.monotonic() - t0) <= budget_s + 5.0
    rec["total_s"] = round(time.monotonic() - t0, 1)
    info["margin_trigger"] = rec
    return info


def _route_plain(inp, out, budget_s: float, seed: int = 0) -> dict:
    """v40's route;'''
assert A in s
s = s.replace(A, B, 1)
C = '''            info["legalize"] = legalize.legalize(out, work / "input.kicad_pcb")
            mask_spots'''
D = '''            info["legalize"] = legalize.legalize(out, work / "input.kicad_pcb")
            if os.environ.get("PCB_MARGIN_TRIGGER"):   # E524
                _TRIG.update(deletions=info["legalize"].get("deleted"), threshold=int(float(os.environ["PCB_MARGIN_TRIGGER"])), legalize_done_s=round(time.monotonic() - t0, 1))
                if margin_trigger_fires(info["legalize"].get("deleted") or 0, os.environ.get("PCB_MARGIN_RESTARTED") == "1"):
                    raise MarginRestart()
            mask_spots'''
assert C in s
s = s.replace(C, D, 1)
open(p, 'w').write(s)
print('ok')
