import re
p="router/fr_keepout/reroute.py"; s=open(p).read()
s=s.replace("MAX_FR_S = 120.0", "EARLY_AT_S = 0.0   # v32 (pcb-vfti): `--reroute-early`: >0 = elapsed second (of the route) by which the stage ends when over EARLY_OPEN open\nEARLY_OPEN = 8\nEARLY_T0 = None    # monotonic start of the route, set by __main__\nMAX_FR_S = 120.0",1)
s=s.replace("""    info["before"] = best
""","""    info["before"] = best
    if EARLY_AT_S and EARLY_T0 is not None:
        cap = EARLY_T0 + EARLY_AT_S - time.monotonic()
        info["early"] = {"open": best[1], "cap_s": round(cap, 1), "fired": False}
        if best[1] > EARLY_OPEN and MIN_S <= cap < remaining_s:
            remaining_s = cap
            info["remaining_s"] = round(remaining_s, 1)
            info["early"]["fired"] = True
""",1)
open(p,"w").write(s)
p="router/fr_keepout/__main__.py"; s=open(p).read()
s=s.replace("""            elif REROUTE:
                info["reroute"] = reroute.reroute(""","""            elif REROUTE:
                reroute.EARLY_T0 = t0
                info["reroute"] = reroute.reroute(""",1)
s=s.replace("""            if FALLBACK and budget_s - (time.monotonic() - t0) >= fallback.MIN_S + FALLBACK_MARGIN_S:
                try:""","""            if FALLBACK and budget_s - (time.monotonic() - t0) >= fallback.MIN_S + FALLBACK_MARGIN_S:
                info["fallback_start_s"] = round(time.monotonic() - t0, 1)
                try:""",1)
s=s.replace("""    if "--repair" in a:""","""    if "--reroute-early" in a:  # v32 (pcb-vfti): reroute stage ends by 55% of the budget when over 8 are open
        a.remove("--reroute-early")
        reroute.EARLY_AT_S = 0.55 * float(a[2]) if len(a) > 2 else 165.0
    if "--repair" in a:""",1)
open(p,"w").write(s)
