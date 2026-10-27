p = "router/e143_launch.py"
s = open(p).read()
s = s.replace('''        "seg": {''', '''        "e161": {"PCB_E161": "1"},  # E161: v40 at the e13 budget, then the plan in the rest of 2x that budget (PCB_E161_TOTAL_S set in run())
        "v40x2": {},                # E161 control: v40 alone, budget doubled in run()
        "seg": {''', 1)
s = s.replace('''    env = dict(os.environ, PCB_STAGES="1", **ARMS.get(arm, {}))
''', '''    env = dict(os.environ, PCB_STAGES="1", **ARMS.get(arm, {}))
    if arm == "v40x2":
        b = 2 * b
    if arm == "e161":
        env["PCB_E161_TOTAL_S"] = str(int(2 * b))
''', 1)
open(p, "w").write(s)
