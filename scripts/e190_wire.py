p = "router/fr_keepout/__main__.py"
s = open(p).read()
old = '''        info["bundle_finish"] = bundle_step.finish_after(out, inp, t0, budget_s)
    return info
'''
new = '''        info["bundle_finish"] = bundle_step.finish_after(out, inp, t0, budget_s)
    if os.environ.get("PCB_E190") == "1" and Path(out).exists():   # E190 (default off): last stage, free-path connections added back one at a time; kept only if shorts and errors do not rise and opens fall
        try:
            from . import last_pass
            info["e190"] = last_pass.last_pass(out, inp, t0 + budget_s - 3.0, extra_args=["grid-rules", "grid-net-width", "grid-legal"])
        except Exception as e:  # optional pass: never lose the routed board to it
            info["e190"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
        snaps.snap(out, "last_pass")
    return info
'''
assert s.count(old) == 1
open(p, "w").write(s.replace(old, new))
