p = "router/e591_launch.py"
s = open(p).read()
NEW = '''def x3_info(arms, settings):
    """x3 mode: fills of the chosen candidates under several placer settings. Output under runs/e591/x3/."""
    x3 = ROOT / "runs/e591/x3"
    L.OUT = x3
    S = L.V10 / BOARD / "place"
    bx = boxes_of(S)
    cps = bigfirst.candidates(bx)
    ref = L.poses((ROOT / "runs/e591/arms" / BOARD / "C009-state0/placed.kicad_pcb").read_text())
    infos = []
    for a in arms:
        i = int(a[1:])
        for st in settings:
            inf = L.build_layout(BOARD, a, st, bigfirst.unit_poses(bx, cps[i]))
            got = L.poses((ROOT / inf["dir"] / "placed.kicad_pcb").read_text()) if inf["p0"] else {}
            inf["moved_vs_C009_state0"] = sum(1 for k, v in got.items() if k in ref and (
                abs(v[0] - ref[k][0]) > 1e-3 or abs(v[1] - ref[k][1]) > 1e-3))
            inf["route"] = inf["p0"]
            infos.append(inf)
            print(json.dumps({k: inf[k] for k in ("arm", "setting", "p0", "moved_vs_C009_state0")}))
    (x3 / "plan.json").write_text(json.dumps({"layouts": infos}, indent=1))


def route_x3():
    import os
    os.environ["PCB_STAGES"] = "1"
    L.OUT = ROOT / "runs/e591/x3"
    plan = json.load(open(L.OUT / "plan.json"))
    rows_f = L.OUT / "rows.jsonl"
    done = {(r["arm"], r["setting"]) for r in map(json.loads, open(rows_f))} if rows_f.is_file() else set()
    for info in plan["layouts"]:
        if (info["arm"], info["setting"]) in done:
            continue
        if not info["route"]:   # a P0 fail counts as a row > 35
            row = {"board": BOARD, "arm": info["arm"], "setting": info["setting"], "opens": None, "P0": False}
        else:
            row = L.route_one(info)
        with open(rows_f, "a") as f:
            f.write(json.dumps(row) + "\\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="", help="x3 mode: candidates to fill/route, e.g. C009,C008")
    ap.add_argument("--settings", default="state0,spread0,ch0.7")
    ap.add_argument("--no-fals", action="store_true", help="x3 mode (implied by --arms)")
'''
s = s.replace("def main():\n    ap = argparse.ArgumentParser()\n", NEW, 1)
s = s.replace('''    OUT.mkdir(parents=True, exist_ok=True)
    route() if a.route else build(a.n, a.jobs)''', '''    if a.arms:
        (ROOT / "runs/e591/x3").mkdir(parents=True, exist_ok=True)
        if a.route:
            route_x3()
        else:
            x3_info(a.arms.split(","), a.settings.split(","))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    route() if a.route else build(a.n, a.jobs)''')
open(p, "w").write(s)
