import re
s = open("router/e487_launch.py").read()
s = s.replace('OUT = ROOT / "runs/builder/e487"', 'OUT = ROOT / "runs/builder/e491"')
s = s.replace('BUS_DIR = {"B": "data/trunks-e485-F", "C": "data/trunks-e484"}', 'BUS_DIR = {"P": "data/trunks-e484", "C2": "data/trunks-e484"}')
s = s.replace('arg("--arms", "A,A2,C")', 'arg("--arms", "P,C2")').replace('arg("--jobs", 3)', 'arg("--jobs", 2)')
s = s.replace('''[dict(s, type="fix") for s in bus["segments"]]''', '''[dict(s, type=BUS_TYPE[arm]) for s in bus["segments"]]''')
s = s.replace('''[dict(v, type="fix") for v in bus.get("vias", [])]''', '''[dict(v, type=BUS_TYPE[arm]) for v in bus.get("vias", [])]''')
s = s.replace('BUS_DIR = {', 'BUS_TYPE = {"P": "normal", "C2": "fix"}   # P: bus planned but movable; C2: exact repeat of E487 arm C\nBUS_DIR = {', 1)
s = s.replace('''        env.update(E487_LOCK_BUS="1", E329_PLAN_DIR''', '''        if arm == "C2":
            env["E487_LOCK_BUS"] = "1"
        env.update(E329_PLAN_DIR''')
s = s.replace('''    row = dict(arm=arm, budget_s=bud)
    if dry:
        return row''', '''    row = dict(arm=arm, budget_s=bud)
    row["env"] = {k: env.get(k) for k in sorted(env) if k.startswith(("E3", "E4", "PCB_"))}
    if dry:
        return row''')
s = s.replace('''    (d / "rows.json").write_text''', '''    try:
        lg = json.loads((d / "log.json").read_text().strip().splitlines()[-1] if False else next(l for l in (d / "log.json").read_text().splitlines() if l.startswith("{")))
        bt = lg.get("fallback", {}).get("batches", [])
        row["fallback"] = dict(batches=len(bt), accepted_batches=sum(1 for b in bt if b["accepted"]), wasted_s=round(sum(b["s"] for b in bt if not b["accepted"]), 1), fallback_s=lg.get("fallback_s"), fr_unrouted=lg.get("fr_final", {}).get("unrouted"))
    except Exception as e:
        row["log_err"] = str(e)[:80]
    (d / "rows.json").write_text''')
s = s.replace('if arm not in ("A", "A2"):\n                cr', 'if True:\n                cr')
s = s.replace("e487_", "e491_").replace("e487s3_", "e491s2_")
# dry: fixed count + env diff
s = s.replace('''            info[a_]["crossers_vs_E477_A_board"] = len(cr)''', '''            info[a_]["crossers_vs_E477_A_board"] = len(cr)
            pl = json.load(open(pf))
            info[a_]["fixed_plan_items"] = sum(1 for x in pl["segments"] + pl.get("vias", []) if x.get("type") == "fix")
            info[a_]["env"] = one(a_)["env"]
        if "P" in info and "C2" in info:
            info["env_diff_P_vs_C2"] = {k: [info["P"]["env"].get(k), info["C2"]["env"].get(k)] for k in set(info["P"]["env"]) | set(info["C2"]["env"]) if info["P"]["env"].get(k) != info["C2"]["env"].get(k)}''')
s = s.replace('(OUT / "s3_dry.json")', '(OUT / "s2_dry.json")')
s = '"""E491 (copy of e487_launch.py): Aleste, arms P (bus planned, type normal, no E487_LOCK_BUS) and C2 (= E487 arm C repeat). Launch (bare): tools/gpu-run e491 uv run python router/e491_launch.py. Dry: --dry. Per-arm rows add fallback batches/wasted seconds."""\n' + s
open("router/e491_launch.py","w").write(s)
