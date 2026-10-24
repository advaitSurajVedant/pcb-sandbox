import re
p = "router/e077_ceiling.py"
s = open(p).read()
s = s.replace("ARMS = [0, 1, 2]  #", "ARMS = [0, 1, 2, 3]  #", 1)
new = '''
CORE_S = 150  # E086 arm 3: seconds of budget given to the bundle core alone (core uses 25% of what it is given: 600)


def prep3(fixture, inp, outdir, core_budget=600):
    """E086 arm 3 (pcbnew side): run our bundle core alone (--core-only) on arm0/input (all copper stripped), keep
    only its tracks and vias on the nets arm 1 keeps (the designer's bus nets), write arm3/input.kicad_pcb.
    Returns core_bus_nets_laid, bus_nets, core_seconds, core_track_mm, designer_track_mm (same nets)."""
    import pcbnew
    designer = pcbnew.LoadBoard(str(FIX / fixture / "raw.kicad_pcb"))
    clr = designer.GetDesignSettings().m_MinClearance / NM or 0.2
    segs = segs_of(designer)
    bus, groups = bus_nets(segs, clr)
    d = Path(outdir) / "arm3"
    d.mkdir(parents=True, exist_ok=True)
    a0 = Path(outdir) / "arm0" / "input.kicad_pcb"
    for ext in (".kicad_pro", ".kicad_dru"):
        r = Path(outdir) / "arm0" / ("input" + ext)
        if r.is_file():
            shutil.copyfile(r, d / ("core" + ext))
            shutil.copyfile(r, d / ("input" + ext))
    t0 = time.monotonic()
    r = subprocess.run(["uv", "run", "python", "-m", "router.bundle_core", str(a0), str(d / "core.kicad_pcb"),
                        str(core_budget), "0", "--core-only"], capture_output=True, text=True, cwd=ROOT,
                       timeout=core_budget + 300)
    secs = round(time.monotonic() - t0, 1)
    (d / "core.log").write_text(r.stdout[-2000:] + "\\n" + r.stderr[-2000:])
    b = pcbnew.LoadBoard(str(d / "core.kicad_pcb"))
    laid, mm = set(), 0.0
    for t in list(b.GetTracks()):
        n = t.GetNetname()
        if n in bus:
            laid.add(n)
            if t.GetClass() != "PCB_VIA":
                mm += t.GetLength() / NM
        else:
            b.Remove(t)
    b.Save(str(d / "input.kicad_pcb"))
    dmm = sum(s[7] for s in segs if s[0] in bus)
    return dict(core_bus_nets_laid=len(laid), bus_nets=len(bus), core_seconds=secs, core_track_mm=round(mm),
                designer_track_mm=round(dmm), core_rc=r.returncode)

'''
s = s.replace("\ndef open_net_names", new + "\ndef open_net_names", 1)
# CLI helper
s = s.replace('    if "--prep" in sys.argv:', '''    if "--prep3" in sys.argv:
        i = sys.argv.index("--prep3")
        print(json.dumps(prep3(*sys.argv[i + 1:i + 4])))
        return
    if "--prep" in sys.argv:''', 1)
# run_board: arm 3
s = s.replace('''    d1 = wd / "arm1"
    secs, rc = route(d1, budget)''', '''    if 3 in ARMS:
        p3 = subprocess.run(["/usr/bin/python3", __file__, "--prep3", row["fixture"], str(ROOT / row["input"]),
                             str(wd)], capture_output=True, text=True, cwd=ROOT)
        i3 = json.loads(p3.stdout.strip().splitlines()[-1])
        if skip_route:
            rows.append(dict(board=row["board"], arm=3, dry=True, **i3))
            return rows
        d3 = wd / "arm3"
        secs, rc = route(d3, budget)
        rows.append(measure(row, 3, d3, secs, rc, dict(base, **i3)))
    if 1 not in ARMS:
        return rows
    d1 = wd / "arm1"
    secs, rc = route(d1, budget)''', 1)
s = s.replace("    for k in (0, 1, 2):\n        a = [x", "    for k in (0, 1, 2, 3):\n        a = [x", 1)
open(p, "w").write(s)
