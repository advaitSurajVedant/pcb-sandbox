p = "router/e077_ceiling.py"
s = open(p).read()
s = s.replace('def prep3(fixture, inp, outdir, core_budget=600):', 'def prep3(fixture, inp, outdir, core_budget=600, name="arm3", pen=""):')
s = s.replace('    d = Path(outdir) / "arm3"\n    d.mkdir', '    d = Path(outdir) / name\n    d.mkdir')
s = s.replace('''    r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", str(a0), str(d / "core.kicad_pcb"),
                        str(core_budget), "0", "--core-only"], capture_output=True, text=True, cwd=ROOT,
                       timeout=core_budget + 300)''', '''    env = dict(os.environ)
    if pen:  # E098: the corridor network steers the core's corridors (arm 3L), w fixed on the dry
        env.update(PCB_E098_PEN=pen, PCB_E098_W=os.environ.get("PCB_E098_W", "3"))
    r = subprocess.run(["/usr/bin/python3", "-m", "router.bundle_core", str(a0), str(d / "core.kicad_pcb"),
                        str(core_budget), "0", "--core-only"], capture_output=True, text=True, cwd=ROOT,
                       timeout=core_budget + 300, env=env)''')
s = s.replace('print(json.dumps(prep3(*sys.argv[i + 1:i + 4])))', 'print(json.dumps(prep3(*sys.argv[i + 1:i + 7])))')
s = s.replace('''    if skip_route:
        info2 = prep_sub(row, wd, [2], open0)
        rows.append(dict(board=row["board"], arm=1, dry=True''', '''    if 4 in ARMS:  # E098 arm 3L = arm 3 with the corridor network steering the core
        pen = wd / "pen.npz"
        mj = wd / "pen.json"
        subprocess.run(["/usr/bin/python3", "-m", "router.learn.corridor.pencache", "extract",
                        str(wd / "arm0" / "input.kicad_pcb"), str(mj)], capture_output=True, text=True, cwd=ROOT)
        subprocess.run(["uv", "run", "python", "-m", "router.learn.corridor.pencache", "netpens", str(mj),
                        "runs/builder/e076/train/t1/model.pt", str(pen)], capture_output=True, text=True, cwd=ROOT)
        subprocess.run(["/usr/bin/python3", __file__, "--prep3", row["fixture"], str(ROOT / row["input"]), str(wd),
                        "600", "arm3L", str(pen)], capture_output=True, text=True, cwd=ROOT)
        i3 = json.loads((wd / "arm3L" / "info.json").read_text())
        if skip_route:
            rows.append(dict(board=row["board"], arm="3L", dry=True, **i3))
            return rows
        d3 = wd / "arm3L"
        secs, rc = route(d3, budget)
        rows.append(measure(row, "3L", d3, secs, rc, dict(base, **i3)))
    if skip_route:
        info2 = prep_sub(row, wd, [2], open0)
        rows.append(dict(board=row["board"], arm=1, dry=True''', 1)
open(p, "w").write(s)
