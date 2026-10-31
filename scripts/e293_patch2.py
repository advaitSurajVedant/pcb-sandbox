from pathlib import Path
m = Path("router/fr_keepout/__main__.py")
t = m.read_text()
t = t.replace('''                dangling.clean(out, rules, rules, t0 + budget_s - 3.0, keep_connected=DANGLING_KEEP)''', '''                dangling.clean(out, rules, rules, t0 + budget_s - 3.0, keep_connected=DANGLING_KEEP or LANE_KEEP_CONNECTED,
                               lane_keys=set(legalize.LOCKED) if LANE_KEEP_CONNECTED else None)''')
t = t.replace('''    if "--dangling-trim-overhang" in a:  # pcb-fvf0 (v45)''', '''    if "--lane-keep-connected" in a:  # E293
        a.remove("--lane-keep-connected")
        globals()["LANE_KEEP_CONNECTED"] = True
    if "--dangling-trim-overhang" in a:  # pcb-fvf0 (v45)''')
m.write_text(t)
