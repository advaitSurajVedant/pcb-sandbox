from pathlib import Path
p = Path("router/fr_keepout/__main__.py"); t = p.read_text()
def sub(old, new):
    global t
    assert t.count(old) == 1, old[:50]
    t = t.replace(old, new)
sub('TIME_SHARES = False  #', 'PROGRESS_WINDOW = False  # E102 (v50): `--progress-window` (with --time-shares): every repair loop stops after max(60 s, 2 %) without a connection\nTIME_SHARES = False  #')
sub("        print('time shares: %s' % shares.apply(budget_s), file=sys.stderr, flush=True)",
    "        print('time shares: %s' % (shares.apply_window(budget_s) if PROGRESS_WINDOW else shares.apply(budget_s)), file=sys.stderr, flush=True)")
sub('''                    info["bundle_ripup"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
''', '''                    info["bundle_ripup"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
            if shares.WINDOW:  # E102: the stages that connected run again while time is left
                info["again"] = _again(info, inp, out, work, t0, budget_s)
''')
sub('def _post_retry(info', '''def _gained(i: dict) -> int:
    f = i.get("fallback") or {}
    return int(f.get("added") or 0) + int((i.get("grid_ripup") or {}).get("kept") or 0) + int((i.get("fr_ripup") or {}).get("kept") or 0)


def _again(info: dict, inp, out, work, t0: float, budget_s: float) -> list:
    """E102: while the last fallback/rip-up pass connected something and time is left, run both again."""
    log, prev = [], _gained(info)
    end = t0 + budget_s - FALLBACK_MARGIN_S
    rules = work / "input.kicad_pcb"
    while prev > 0 and end - time.monotonic() >= fallback.MIN_S + 10.0:
        rec: dict = {"round": len(log) + 1}
        log.append(rec)
        t1 = time.monotonic()
        try:
            if FALLBACK:
                fb = fallback.fallback(out, rules, end)
                rec["fallback_added"] = int(fb.get("added") or 0)
            if (repair.FR_RIPUP or GRID_RIPUP) and end - time.monotonic() >= 40.0:
                from eval import metrics as _m
                from router.fr_keepout import ripup as _rip

                def _key(p):
                    if repair.FR_RIPUP_DRC:
                        return reroute._score(p, rules, work)
                    t = _m.tiers(inp, p)
                    rj = t["detail"].get("required_joins") or {}
                    return (t["T1_shorts"] or 0, (rj.get("suite_nets") or 0) - (rj.get("made") or 0), t["T3_drc_errors"] or 0)
                if GRID_RIPUP:
                    rec["grid_kept"] = _rip.ripup(out, rules, work, end, _key)["kept"]
                if repair.FR_RIPUP:
                    rec["fr_kept"] = _rip.ripup_fr(out, rules, work, end, _key, NO_FANOUT)["kept"]
        except Exception as e:  # noqa: BLE001  optional pass
            rec["error"] = f"{type(e).__name__}: {str(e)[:120]}"
            break
        rec["s"] = round(time.monotonic() - t1, 1)
        prev = rec.get("fallback_added", 0) + rec.get("grid_kept", 0) + rec.get("fr_kept", 0)
        rec["gained"] = prev
    snaps.snap(out, "again")
    return log


def _post_retry(info''')
sub('''    if "--board-rules" in a:''', '''    if "--progress-window" in a:
        a.remove("--progress-window")
        PROGRESS_WINDOW = True
    if "--board-rules" in a:''')
sub('time.monotonic() + (shares.share(GRID_RIPUP_S, budget_s) if shares.ENABLED else GRID_RIPUP_S))',
    'time.monotonic() + (budget_s if shares.WINDOW else shares.share(GRID_RIPUP_S, budget_s) if shares.ENABLED else GRID_RIPUP_S))')
# post-retry: window mode stops after a try that kept nothing
sub('''            log.append(rec)
            print("post-retry %d''', '''            log.append(rec)
            if shares.WINDOW and not rec["kept"]:
                break
            print("post-retry %d''')
p.write_text(t)
