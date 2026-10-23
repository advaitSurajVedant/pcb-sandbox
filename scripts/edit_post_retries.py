"""pcb-oz62 part 2: one-shot patch adding --post-retries to router/fr_keepout (already applied; kept for the record)."""
from pathlib import Path

p = Path("router/fr_keepout/fallback.py")
s = p.read_text()
a = "    todo = _by_order(todo, net_order)\n    seen: set = set()\n"
assert s.count(a) == 1
s = s.replace(a, '''    if SHUFFLE_SEED is not None and todo and not net_order:  # pcb-oz62 (v43): a post-retry tries another net order
        names = sorted({t[0] for t in todo})
        random.Random(SHUFFLE_SEED).shuffle(names)
        net_order = names
        info["shuffle_seed"] = SHUFFLE_SEED
    todo = _by_order(todo, net_order)
    seen: set = set()
''')
s = s.replace("\ndef fallback(out,", "\nSHUFFLE_SEED = None  # pcb-oz62: None = unchanged order; an int shuffles the nets of the open connections with it\n\n\ndef fallback(out,", 1)
if "\nimport random" not in s:
    s = s.replace("\nimport ", "\nimport random\nimport ", 1)
p.write_text(s)

p = Path("router/fr_keepout/__main__.py")
s = p.read_text()
a = '''                info["fallback_start_s"] = round(time.monotonic() - t0, 1)
                try:
                    info["fallback"] = fallback.fallback(out, work / "input.kicad_pcb", t0 + budget_s - FALLBACK_MARGIN_S)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["fallback"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
'''
assert s.count(a) == 1
s = s.replace(a, '''                info["fallback_start_s"] = round(time.monotonic() - t0, 1)
                if POST_RETRIES > 0:  # pcb-oz62 (v43): the state a post-retry restores
                    shutil.copyfile(out, work / "pre_fallback.kicad_pcb")
                try:
                    info["fallback"] = fallback.fallback(out, work / "input.kicad_pcb", t0 + budget_s - FALLBACK_MARGIN_S)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["fallback"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
                info["fallback_s"] = round(time.monotonic() - t0 - info["fallback_start_s"], 1)
''')
b = '''        info = _route(inp, out, budget_s - (DANGLING_RESERVE_S if DANGLING_CLEAN else 0.0), seed)
        return _dangling(info, inp, out, t0, budget_s) if DANGLING_CLEAN else info'''
assert s.count(b) == 1
s = s.replace(b, '''        info = _route(inp, out, budget_s - (DANGLING_RESERVE_S if DANGLING_CLEAN else 0.0), seed)
        return _post_retry(_dangling(info, inp, out, t0, budget_s), out, t0, budget_s) if DANGLING_CLEAN else info''')
c = '''    info["total_s"] = round(time.monotonic() - t0, 2)
    return _dangling(info, inp, out, t0, budget_s) if DANGLING_CLEAN else info
'''
assert s.count(c) == 1
s = s.replace(c, '''    info["total_s"] = round(time.monotonic() - t0, 2)
    return _post_retry(_dangling(info, inp, out, t0, budget_s), out, t0, budget_s) if DANGLING_CLEAN else info
''')
new = '''POST_RETRIES = 0  # pcb-oz62 (v43): `--post-retries K` re-runs fallback + dangling clean-up up to K times while the board is unclean
POST_GUARD = 1.5  # a try starts only if the time left >= POST_GUARD x the first try's seconds + POST_SLACK_S
POST_SLACK_S = 60.0


def _post_retry(info: dict, out, t0: float, budget_s: float) -> dict:
    """After the dangling clean-up: while the board has an open connection or a short, restore the state saved before
    the fallback, shuffle the net order with random.Random(try index), run fallback + dangling clean-up again, keep the
    try with the fewest (shorts, opens, errors) (earlier try wins ties; a try with a short never beats one without)."""
    if POST_RETRIES <= 0:
        return info
    log: list = []
    info["post_retry"] = log
    out = Path(out)
    try:
        from router.fr_keepout import dangling
        work = out.resolve().parent / "fr-work"
        pre, rules = work / "pre_fallback.kicad_pcb", work / "input.kicad_pcb"
        if not out.exists() or not pre.exists():
            log.append({"skipped": "no saved state"})
            return info
        ts = time.monotonic()
        best = reroute._score(out, rules, work)
        score_s = time.monotonic() - ts
        seg = (info.get("fallback_s") or 0.0) + ((info.get("dangling") or {}).get("s") or 0.0) + score_s
        log.append({"try": 1, "s": round(seg, 1), "score": list(best), "kept": True})
        best_bytes = None
        for k in range(2, POST_RETRIES + 2):
            if best[0] == 0 and best[1] == 0:
                break
            left = budget_s - (time.monotonic() - t0)
            need = POST_GUARD * seg + POST_SLACK_S
            if left < need:
                log.append({"try": k, "skipped": "time", "left_s": round(left, 1), "need_s": round(need, 1)})
                break
            if best_bytes is None:
                best_bytes = out.read_bytes()
            t1 = time.monotonic()
            rec: dict = {"try": k}
            fallback.SHUFFLE_SEED = k
            try:
                shutil.copyfile(pre, out)
                fallback.fallback(out, rules, t0 + budget_s - FALLBACK_MARGIN_S)
                dangling.clean(out, rules, rules, t0 + budget_s - 3.0, keep_connected=DANGLING_KEEP)
                sc = reroute._score(out, rules, work)
                rec["score"] = list(sc)
                rec["kept"] = _better(sc, best)
                if rec["kept"]:
                    best, best_bytes = sc, out.read_bytes()
            except Exception as e:  # a failed try never loses the routed board
                rec["error"] = f"{type(e).__name__}: {str(e)[:150]}"
                rec["kept"] = False
            finally:
                fallback.SHUFFLE_SEED = None
                out.write_bytes(best_bytes)
            rec["s"] = round(time.monotonic() - t1, 1)
            log.append(rec)
            print("post-retry %d: score %s, %.0f s, kept %s" % (k, rec.get("score"), rec["s"],
                  "yes" if rec["kept"] else "no"), file=sys.stderr, flush=True)
        info["post_retry_final"] = list(best)
    except Exception as e:  # optional pass: never lose the routed board to it
        log.append({"error": f"{type(e).__name__}: {str(e)[:150]}"})
    info["total_s"] = round(time.monotonic() - t0, 2)
    return info


def _dangling(info: dict,'''
assert s.count("def _dangling(info: dict,") == 1
s = s.replace("def _dangling(info: dict,", new, 1)
d = '''    if "--retry-left" in a:'''
assert s.count(d) == 1
s = s.replace(d, '''    if "--post-retries" in a:  # pcb-oz62 (v43)
        i = a.index("--post-retries")
        globals()["POST_RETRIES"] = int(a[i + 1])
        del a[i:i + 2]
    if "--retry-left" in a:''', 1)
p.write_text(s)
