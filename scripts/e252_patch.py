p="router/fr_keepout/__main__.py"
s=open(p).read()
a='''    if os.environ.get("PCB_E190") == "1" and Path(out).exists():   # E190'''
b='''    if os.environ.get("PCB_OWN_FINISHER") == "1" and Path(out).exists():   # E252 (default off): last stage, round 1 of our two-layer search on the opens left; a wire stays only if batch DRC shows 0 new shorts and 0 new errors; clean boards untouched
        info["own_finisher"] = _own_finish(out, inp, budget_s)
        snaps.snap(out, "own_finisher")
'''
assert a in s
s=s.replace(a,b+a,1)
c='''def _e161_plan('''
d='''def _own_finish(out, inp, budget_s: float) -> dict:
    """E252: the own-search finisher on a board that still has opens; extra time = PCB_OWN_FINISHER_SHARE (default 0.5) of the board's budget."""
    try:
        from router.finish import own_finisher as of
        opens = of._opens(out, inp)
        if not opens:
            return {"skipped": "no opens"}
        work = Path(out).resolve().parent / "own-finisher"
        work.mkdir(parents=True, exist_ok=True)
        res = of.finish(out, inp, work, rounds=1, budget_s=budget_s * float(os.environ.get("PCB_OWN_FINISHER_SHARE", "0.5")), opens=opens)
        fin = Path(res.get("final", ""))
        if res.get("new_shorts", 1) == 0 and res.get("new_drc", 1) == 0 and fin.is_file() and fin.resolve() != Path(out).resolve() \\
                and res.get("opens_after", 1 << 30) < res.get("opens_before", 0):
            shutil.copyfile(fin, out)
            res["applied"] = True
        res.setdefault("applied", False)
        print("own_finisher: " + json.dumps(res), file=sys.stderr, flush=True)
        return res
    except Exception as e:  # optional stage: never lose the routed board to it
        return {"error": f"{type(e).__name__}: {str(e)[:150]}"}


'''
s=s.replace(c,d+c,1)
open(p,"w").write(s)
