p='scripts/window_clip.py'
s=open(p).read()
s=s.replace('''def run_board(short, n):
    name, rd''','''def run_board(short, n, only=None):
    if only is None:   # one fresh process per window: pcbnew board proxies go stale after several loads
        for wi in range(n):
            subprocess.run(["/usr/bin/python3", __file__, "run", short, "--only", str(wi)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            f = OUT / f"{short}_w{wi}.json"
            print(json.dumps(json.load(open(f))[0]) if f.exists() else f"{short} w{wi} FAILED", flush=True)
        return
    name, rd''')
s=s.replace("    for wi, win in enumerate(wins[:n]):\n        wb = R3.shrink_box","    for wi, win in enumerate(wins[:n]):\n        if wi != only:\n            continue\n        wb = R3.shrink_box")
s=s.replace('json.dump(rows, open(OUT / (short + ".json"), "w"), indent=1)','json.dump(rows, open(OUT / f"{short}_w{wi}.json", "w"), indent=1)')
s=s.replace('''        p = OUT / (s + ".json")
        if p.exists():
            rows += json.load(open(p))''','''        for wi in range(3):
            p = OUT / f"{s}_w{wi}.json"
            if p.exists():
                rows += json.load(open(p))''')
s=s.replace('''        run_board(sys.argv[2], int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 3)''','''        run_board(sys.argv[2], int(sys.argv[sys.argv.index("--n") + 1]) if "--n" in sys.argv else 3,
                  int(sys.argv[sys.argv.index("--only") + 1]) if "--only" in sys.argv else None)''')
open(p,'w').write(s)
