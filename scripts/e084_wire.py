p = "router/fr_keepout/__main__.py"
s = open(p).read()
a = '            snaps.snap(out, "fallback")\n            if repair.ENABLED:'
assert s.count(a) == 1
b = '''            snaps.snap(out, "fallback")
            if LEARNED_VIAS:  # E084 (opt-in --learned-vias): grouped-via finisher with the network's via spots
                try:
                    from router.finish import learned_stage
                    info["learned_vias"] = learned_stage.learned_vias(
                        out, inp, work, t0 + budget_s - FALLBACK_MARGIN_S)
                    print("learned-vias: %s" % json.dumps(info["learned_vias"]), file=sys.stderr, flush=True)
                except Exception as e:  # optional pass: never lose the routed board to it
                    info["learned_vias"] = {"error": f"{type(e).__name__}: {str(e)[:150]}"}
                snaps.snap(out, "learned-vias")
            if repair.ENABLED:'''
s = s.replace(a, b)
s = s.replace("PROGRESS_WINDOW = False", "LEARNED_VIAS = False  # E084: `--learned-vias`\nPROGRESS_WINDOW = False", 1)
c = '    if "--progress-window" in a:'
assert c in s
s = s.replace(c, '    if "--learned-vias" in a:\n        a.remove("--learned-vias")\n        LEARNED_VIAS = True\n' + c, 1)
open(p, "w").write(s)
