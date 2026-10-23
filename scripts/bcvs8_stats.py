import pstats, sys
for p in sys.argv[1:]:
    s = pstats.Stats(p)
    print("##", p, "total", round(s.total_tt, 1))
    for key in ("cumulative", "tottime"):
        s.sort_stats(key)
        rows = sorted(s.stats.items(), key=lambda kv: kv[1][3] if key == "cumulative" else kv[1][2], reverse=True)[:12]
        print(key)
        for (f, l, n), (cc, nc, tt, ct, _) in rows:
            print(f"  {f.split('/')[-1]}:{l}:{n} calls={nc} own={tt:.1f} cum={ct:.1f}")
