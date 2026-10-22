import re
p='router/fr_keepout/dangling.py'; s=open(p).read()
s=s.replace('def clean(out, rules_input, input_board, deadline: float, clock=time.monotonic) -> dict:',
 'def clean(out, rules_input, input_board, deadline: float, clock=time.monotonic, keep_connected: bool = False,\n          run_drc=None) -> dict:')
s=s.replace('''    info = {"rounds": 0, "deleted": 0, "left": None, "by_deadline": False, "s": 0.0}''',
'''    info = {"rounds": 0, "deleted": 0, "left": None, "by_deadline": False, "s": 0.0}
    run_drc = run_drc or (lambda: drc.run(out, rules_from=rules_input, severity_overrides=metrics.POLICY,
                                          return_report=True))
    # pcb-7ji9 (v42, opt-in): a round whose deletions raise the open-connection count is undone and its items are
    # never deleted again. backup = file bytes before the last unverified round; prev_opens = opens before it.
    guard = {"rounds": 0, "undone": 0, "opens_before": None, "opens_after": None}
    backup = None
    prev_opens = None
    protected: set = set()
    last_round: set = set()''')
s=s.replace('''    while info["rounds"] < MAX_ROUNDS:
        if clock() + est > deadline:
            info["by_deadline"] = True
            break
        t1 = clock()
        rep = drc.run(out, rules_from=rules_input, severity_overrides=metrics.POLICY, return_report=True)
        est = max(5.0, 1.5 * (clock() - t1))
        info["rounds"] += 1
''','''    while info["rounds"] < MAX_ROUNDS or (keep_connected and backup is not None):
        if clock() + est > deadline:
            info["by_deadline"] = True
            break
        t1 = clock()
        rep = run_drc()
        est = max(5.0, 1.5 * (clock() - t1))
        info["rounds"] += 1
        if keep_connected:
            opens = rep.get("unconnected")
            if guard["opens_before"] is None:
                guard["opens_before"] = opens
            if backup is not None and opens is not None and prev_opens is not None and opens > prev_opens:
                out.write_bytes(backup)  # undo the round that opened a connection
                info["deleted"] -= len(last_round)
                protected |= last_round
                guard["undone"] += 1
                opens = prev_opens
                rep = None
            backup = None
            prev_opens = opens
            guard["opens_after"] = opens
            if rep is None:  # board restored: look again, now without the protected items
                rep = run_drc()
                guard["rounds"] += 1
            guard["rounds"] += 1
            if info["rounds"] > MAX_ROUNDS:
                break
''')
s=s.replace('''        kill = named - in_uuids
''','''        kill = named - in_uuids - protected
''')
s=s.replace('''        tree = sexpr.parse_file(out)
        tree[:]''','''        if keep_connected:
            backup = out.read_bytes()
            last_round = set(kill)
        tree = sexpr.parse_file(out)
        tree[:]''')
s=s.replace('''    info["s"] = round(clock() - t0, 1)''','''    if keep_connected:
        info["guard"] = guard
    info["s"] = round(clock() - t0, 1)''')
open(p,'w').write(s)
