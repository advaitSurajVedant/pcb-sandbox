p = "router/fr_keepout/e182_both.py"
s = open(p).read()
i = s.index("def main(")
j = s.index("    info = {")
new = '''def _kill(p):
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
    p.wait()


def _score(w: Path, q):
    try:
        q.put((w.name, key(w), None))
    except Exception as ex:  # a scoring failure must not lose the board
        q.put((w.name, None, repr(ex)[:200]))


def main(a: list[str]) -> int:
    inp, out, budget, seed = Path(a[0]), Path(a[1]), float(a[2]), a[3]
    flags = a[4:]
    t0 = time.monotonic()
    reserve = min(RESERVE_MAX, max(30.0, RESERVE_FRAC * budget))  # scoring both boards (in parallel)
    b = max(10.0, budget - reserve)
    work = out.parent / "e182_arms"
    sdir = suite_dir(out)
    procs = {n: _start(n, work / n, inp, b, seed, flags, sdir) for n in ARMS}
    killed = []
    for n, p in procs.items():  # hard stop: each arm's process group dies at the arm budget
        try:
            p.wait(timeout=max(1.0, b - (time.monotonic() - t0)))
        except subprocess.TimeoutExpired:
            _kill(p)
            killed.append(n)
    done = [n for n in ARMS if (work / n / "routed.kicad_pcb").exists() and n not in killed]
    keys, best = {}, None
    if len(done) == 1:
        best = done[0]
    elif len(done) > 1:
        import multiprocessing as mp
        q = mp.Queue()
        ps = [mp.Process(target=_score, args=(work / n, q)) for n in done]
        for pr in ps:
            pr.start()
        left = max(5.0, budget - (time.monotonic() - t0) - 5.0)
        for _ in ps:
            try:
                n, k, err = q.get(timeout=left)
            except Exception:
                break
            if err:
                keys[n + "_err"] = err
            else:
                keys[n] = tuple(k)
            left = max(1.0, budget - (time.monotonic() - t0) - 5.0)
        for pr in ps:
            if pr.is_alive():
                pr.kill()
        for n in done:  # v40 first: wins ties
            if n in keys and (best is None or keys[n] < keys[best]):
                best = n
        if best is None:
            best = done[0]  # nothing scored in time: the v40 arm's board
'''
s = s[:i] + new + s[j:]
s = s.replace("import os\n", "import os\nimport signal\n", 1)
s = s.replace("BAD = 10 ** 9\n", "BAD = 10 ** 9\nRESERVE_FRAC, RESERVE_MAX = 0.03, 120.0\n")
s = s.replace('"keys": keys, "arm_budget_s": b,', '"keys": {k: list(v) if not isinstance(v, str) else v for k, v in keys.items()}, "killed": killed, "arm_budget_s": b,')
open(p, "w").write(s)
