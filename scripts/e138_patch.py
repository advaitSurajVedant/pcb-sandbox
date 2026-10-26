p = "router/fr_keepout/__main__.py"
s = open(p).read()
s = s.replace("""        inp, plan_info = _e136_plan(inp, out, budget_s)
    info = _route_v40(inp, out, budget_s, seed)""", """        tp = time.monotonic()
        inp, plan_info = _e136_plan(inp, out, budget_s)
        arm = os.environ.get("PCB_E138_ARM", "")   # E138 (default off): A = Freerouting keeps v40's full clock on top of the plan's time; B = A + DRC-bad plan copper removed
        if arm in ("A", "B"):
            if arm == "B" and plan_info and "error" not in plan_info:
                plan_info["e138_removed"] = _e138_strip(inp)
            budget_s = budget_s + (time.monotonic() - tp)
            print("e138: arm %s, budget now %.0f s" % (arm, budget_s), file=sys.stderr, flush=True)
    info = _route_v40(inp, out, budget_s, seed)""")
s = s.replace("""def _route_v40(inp, out, budget_s""", '''def _e138_strip(plan) -> dict:
    """E138 arm B: delete every plan track or via that sits in a DRC error the plan board has and the input has not (KiCad's python)."""
    root = Path(__file__).resolve().parents[2]
    r = subprocess.run(["/usr/bin/python3", "-m", "router.fr_keepout.e138_strip", str(plan)], cwd=root, capture_output=True, text=True)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        return {"error": (r.stderr or "")[-200:]}


def _route_v40(inp, out, budget_s''', 1)
open(p, "w").write(s)
