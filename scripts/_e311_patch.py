p = "router/e311_launch.py"
s = open(p).read()
s = s.replace("import json\nimport shutil\n", "import json\nimport os\nimport shutil\nimport signal\nimport subprocess\nimport time\n")
s = s.replace("from router.e292_launch import ROUTER, SIDE, run  # noqa: E402\n", '''from router.e292_launch import ROUTER, SIDE  # noqa: E402


def run(cmd, log, limit_s):
    """Like e292_launch.run, but the child gets its own process group and the whole group is killed on timeout."""
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    t0 = time.time()
    with open(log, "w") as f:
        p = subprocess.Popen(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, env=env, start_new_session=True)
        try:
            p.wait(timeout=limit_s)
            st = "ok" if p.returncode == 0 else "exit %d" % p.returncode
        except subprocess.TimeoutExpired:
            st = "timeout"
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
    return st, round(time.time() - t0, 1)


def log_elapsed(d):
    try:
        for ln in reversed((d / "router.log").read_text().splitlines()):
            if ln.startswith("{") and "elapsed_s" in ln:
                return json.loads(ln)["elapsed_s"]
    except Exception:
        pass
    return None


def label(row, d, placed, routed):
    for ext in SIDE:
        if (d / ("placed" + ext)).exists() and not (d / ("routed" + ext)).exists():
            shutil.copy(d / ("placed" + ext), d / ("routed" + ext))
    try:
        import autopsy
        from eval import metrics
        from router.search import learned_pick as lp
        t = metrics.tiers(str(d / "input.kicad_pcb"), str(routed))
        a = autopsy.autopsy(str(routed), str(d / "input.kicad_pcb"))
        row.update({"unconnected_legal": t["detail"]["unconnected_legal"], "required": t["detail"]["required"],
                    "shorts": t["T1_shorts"], "drc_errors": t["T3_drc_errors"], "T0": t["T0_integrity_ok"],
                    "classes": a.get("classes"), "vias": (a.get("vias") or {}).get("ours"),
                    "features": lp.features(placed)})
        row["status"] = "ok"
    except Exception as e:
        row["status"] = "label failed: %s" % str(e)[:120]
    return row
''')
i = s.index("    cmd = [a.replace")
j = s.index('    (d / "row.json")')
s = s[:i] + '''    rj = d / "row.json"
    if rj.is_file():
        try:
            old = json.loads(rj.read_text())
            if old.get("status") == "ok":
                return old
        except Exception:
            pass
    if relabel:  # no routing: only dirs whose routed board is newer than the placed one
        if not routed.is_file() or routed.stat().st_mtime < placed.stat().st_mtime:
            return None
        row["route_s"] = log_elapsed(d)
        label(row, d, placed, routed)
    else:
        cmd = [a.replace("{i}", str(placed)).replace("{o}", str(routed)).replace("{b}", "%g" % b) for a in ROUTER]
        st, secs = run(cmd, d / "router.log", 2 * b + 600)  # e182_both runs two arms one after the other
        row["route_s"] = secs
        if routed.is_file() and routed.stat().st_mtime >= placed.stat().st_mtime:
            label(row, d, placed, routed)  # label even after a timeout when a routed board exists
            if st != "ok" and row["status"] == "ok":
                row["note"] = "route " + st
        else:
            row["status"] = "route " + st
''' + s[j:]
s = s.replace("def one(job):\n    board, lay, out, budget = job", "def one(job, relabel=False):\n    board, lay, out, budget = job")
s = s.replace('    ap.add_argument("--dry"', '    ap.add_argument("--relabel", action="store_true")\n    ap.add_argument("--dry"')
s = s.replace('open(out / "rows.jsonl", "w") as f:\n        for r in ex.map(one, jobs):\n', 'open(out / "rows.jsonl", "a" if a.relabel else "w") as f:\n        for r in ex.map(lambda j: one(j, a.relabel), jobs):\n            if r is None:\n                continue\n')
open(p, "w").write(s)
