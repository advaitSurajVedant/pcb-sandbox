import re
p="router/fr_keepout/e182_both.py"
s=open(p).read()
a=s.index("    procs = {n: _start")
z=s.index("    if best:  # E196")
new='''    # E203 step 3: the v40 arm is plain v40 (same call, no extra env), run FIRST with the whole arm budget; the plan arm
    # runs only if the v40 arm's board is not clean (0 shorts, completion 1.0, 0 rule errors); the better one is kept.
    import multiprocessing as mp
    killed, keys, rt, done = [], {}, {}, []

    def run_arm(n, bb):
        ta = time.monotonic()
        pr = _start(n, work / n, inp, bb, seed, flags, sdir)
        try:
            pr.wait(timeout=max(1.0, bb))
        except subprocess.TimeoutExpired:
            _kill(pr)
            killed.append(n)
        rt[n] = round(time.monotonic() - ta, 1)
        if (work / n / "routed.kicad_pcb").exists() and n not in killed:
            done.append(n)
            q = mp.Queue()
            sp = mp.Process(target=_score, args=(work / n, q, sdir))
            sp.start()
            try:
                _, k, err = q.get(timeout=max(30.0, reserve))
                if err:
                    keys[n + "_err"] = err
                else:
                    keys[n] = tuple(k)
            except Exception:
                pass
            if sp.is_alive():
                sp.kill()

    def clean(n):
        k = keys.get(n)
        return k is not None and k[0] == 0 and k[1] <= -1.0 and k[2] == 0 and not os.environ.get("PCB_E203_FORCE_BOTH")

    run_arm("v40", b)
    if not clean("v40"):
        run_arm("plan", b)
    best = None
    for n in ("v40", "plan"):  # v40 first: wins ties
        if n in keys and (best is None or keys[n] < keys[best]):
            best = n
    if best is None and done:
        best = done[0]
'''
s=s[:a]+new+s[z:]
s=s.replace('"killed": killed, "arm_budget_s": b,','"killed": killed, "arm_budget_s": b, "runtime_s": rt,')
s=s.replace("ARMS = {\"v40\": {}, ","ARMS = {\"v40\": {}, ")
open(p,"w").write(s)
