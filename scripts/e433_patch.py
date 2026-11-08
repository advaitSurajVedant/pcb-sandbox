p="router/e429_e413_launch.py"
s=open(p).read()
s=s.replace("import argparse, json, os, subprocess, sys\n","import argparse, json, os, shutil, subprocess, sys, time\n")
s=s.replace("15 board jobs","18 board jobs (15 + 3 E433 arms)").replace("Cap = min(15,","Cap = min(18,")
s=s.replace('''    r = (L9.job if kind == "e429" else L3.job)(args)
    d = ROOT / "runs/builder" / kind / args[2]''','''    r = {"e429": L9.job, "e413": L3.job, "e433": floor_job}[kind](args)
    d = ROOT / "runs/builder" / kind / args[2]''')
s=s.replace('''def run(x):''','''E433_BOARD = "kitspace_120-channel-test-board"


def floor_job(x):
    """E433: v63 (no pour guard) on 120-channel with E432_FLOOR=0.23. Work: runs/builder/e433/<tag>/work/<board>/routed.kicad_pcb."""
    b, bud, tag, seed = x
    from router import e335_lay_search as e5
    t0 = time.time()
    a = e5.ap()
    src, inp = e5.board_paths(b)
    wd = ROOT / "runs/builder/e433" / tag / "work" / b
    shutil.rmtree(wd, ignore_errors=True)
    wd.mkdir(parents=True)
    shutil.copy(inp, wd / "input.kicad_pcb")
    for e in ("kicad_pro", "kicad_dru"):
        if (src / ("input." + e)).exists():
            shutil.copy(src / ("input." + e), wd / ("input." + e))
    env = dict(os.environ, PCB_E190="1", PCB_E329="1", E329_PLAN_DIR=str(ROOT / "data/trunks"), PCB_STAGES="1", E432_FLOOR="0.23")
    env.pop("PCB_POUR_GUARD", None)
    row = dict(exp="E433", board=b, budget_s=bud, tag=tag, floor=0.23)
    out = wd / "routed.kicad_pcb"
    try:
        with open(wd / "log.txt", "w") as lg:
            subprocess.run(["uv", "run", "python", "-m", "router.fr_keepout", str(wd / "input.kicad_pcb"), str(out), str(bud), str(seed)] + L9.FLAGS,
                           cwd=ROOT, env=env, stdout=lg, stderr=subprocess.STDOUT, timeout=bud * 1.3 + 300)
    except Exception as e:
        row["run_err"] = str(e)[:80]
    row["secs"] = round(time.time() - t0, 1)
    if not out.exists():
        return dict(row, status="no_output")
    try:
        des = a._designer(ROOT, "pcbench__" + b) or a._designer(ROOT, b)
        r = a.autopsy(str(out), str(wd / "input.kicad_pcb"), str(des) if des else None)
        row.update(status="ok", opens=r["opens"], classes=r["classes"], vias=r["vias"]["ours"], connections=r["connections"])
    except Exception as e:
        row["status"] = "scoreerr:" + str(e)[:80]
    return row


def run(x):''',1)
s=s.replace('''    for tag in ("r1", "r2", "r3"):
        jobs += [("e429", (L9.SHORT[k], bud(L9.SHORT[k]), tag, 0)) for k in L9.SHORT]''','''    for tag, ftag in (("r1", "f1"), ("r2", "f2"), ("r3", "f3")):
        jobs += [("e429", (L9.SHORT[k], bud(L9.SHORT[k]), tag, 0)) for k in L9.SHORT]
        jobs.append(("e433", (E433_BOARD, bud(E433_BOARD), ftag, 0)))''')
open(p,"w").write(s)
