p = "router/e492_launch.py"
s = open(p).read()


def r(a, b):
    global s
    assert a in s, a
    s = s.replace(a, b)


r('"""E491 (copy', '"""E492: Aleste, ONE job, 3 arms (A plain, P designer bus movable, O E485 one-layer F.Cu bus movable; all items type normal, nothing fixed). Launch (bare): tools/gpu-run e492 uv run python router/e492_launch.py. Dry: --dry.\n"""\n"""E491 (copy')
r('runs/builder/e491"', 'runs/builder/e492"')
r('BUS_TYPE = {"P": "normal", "C2": "fix"}', 'BUS_TYPE = {"P": "normal", "O": "normal"}')
r('BUS_DIR = {"P": "data/trunks-e484", "C2": "data/trunks-e484"}', 'BUS_DIR = {"P": "data/trunks-e484", "O": "data/trunks-e485-F"}')
r('int(arg("--jobs", 2))', 'int(arg("--jobs", 3))')
r('arg("--arms", "P,C2")', 'arg("--arms", "A,P,O")')
r('''        if arm == "C2":
            env["E487_LOCK_BUS"] = "1"
''', '')
r('"e491_"', '"e492_"')
r('"e491s2_"', '"e492s1_"')
r('''            if a_ in ("A", "A2"):
                info["A"] = dict(plan="data/trunks (old KK, movable)", planned=plan_stats(ROOT / "data/trunks" / (KEY + ".json")))
                continue
''', '''            if a_ in ("A", "A2"):
                pl = json.load(open(ROOT / "data/trunks" / (KEY + ".json")))
                info["A"] = dict(plan="data/trunks (plain, no E322_TRUNKS)", planned=plan_stats(ROOT / "data/trunks" / (KEY + ".json")),
                                 env=one("A")["env"],
                                 fixed_plan_items=sum(1 for x in pl["segments"] + pl.get("vias", []) if x.get("type") == "fix"))
                continue
''')
r('''        if "P" in info and "C2" in info:
            info["env_diff_P_vs_C2"] = {k: [info["P"]["env"].get(k), info["C2"]["env"].get(k)] for k in set(info["P"]["env"]) | set(info["C2"]["env"]) if info["P"]["env"].get(k) != info["C2"]["env"].get(k)}
''', '''        for x in ("P", "O"):
            if "A" in info and x in info:
                info["env_diff_A_vs_" + x] = {k: [info["A"]["env"].get(k), info[x]["env"].get(k)] for k in set(info["A"]["env"]) | set(info[x]["env"]) if info["A"]["env"].get(k) != info[x]["env"].get(k)}
''')
r('s2_dry.json', 's1_dry.json')
open(p, "w").write(s)
