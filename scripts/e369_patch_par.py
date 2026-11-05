from pathlib import Path
p = Path("router/fr_keepout/plan_best_of.py"); s = p.read_text()
a = s.index("    res, secs = [], []\n"); b = s.index("    best, bi = -1.0, None")
new = '''    def lay(k):
        env = dict(os.environ, PCB_PLAN_BEST_OF="")
        env.pop("E365_VAR", None)
        if k:
            env["E365_VAR"] = str(k)
        out = "%s.v%d" % (dst, k); t0 = time.time()
        try:
            p = subprocess.run([sys.executable, "-m", "router.fr_keepout.lane_ribbon_lay", src, out], env=env,
                               capture_output=True, text=True, check=True)
            r = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            r = None
        return r, round(time.time() - t0, 1)
    # E369 s5: variants are independent subprocesses; lay them at once (workers = min(K, cores//2)); results equal the serial ones
    nw = max(1, min(K, (os.cpu_count() or 2) // 2)) if os.environ.get("PCB_PLAN_PAR", "1") == "1" else 1
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(nw) as ex:
        out_ = list(ex.map(lay, range(K)))
    res = [o[0] for o in out_]; secs = [o[1] for o in out_]
'''
p.write_text(s[:a] + new + s[b:])
