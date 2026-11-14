from pathlib import Path
p = Path("router/fr_keepout/__main__.py")
s = p.read_text()
a = '''    t0 = time.monotonic()
    global _E190_RESERVE_S
'''
b = '''    t0 = time.monotonic()
    fin_s = 0.0   # E538: static finisher share, carved off the whole budget up front (Freerouting's job_timeout and the last pass see budget - fin_s)
    if os.environ.get("PCB_FIN_STATIC") == "1" and os.environ.get("PCB_OWN_FINISHER") == "1":
        fin_s = min(_FIN_STATIC_CAP_S, max(_FIN_STATIC_MIN_S, _FIN_STATIC_SHARE * budget_s))
        budget_s = budget_s - fin_s
        print("e538: finisher share %.0f s, router budget %.0f s" % (fin_s, budget_s), file=sys.stderr, flush=True)
    global _E190_RESERVE_S
'''
assert s.count(a) == 1
s = s.replace(a, b)
a = '''    _after = os.environ.get("PCB_FINISHER_ORDER") == "after"   #'''
assert s.count(a) == 1
s = s.replace('''    if os.environ.get("PCB_OWN_FINISHER") == "1" and _after and Path(out).exists():''',
 '''    if os.environ.get("PCB_OWN_FINISHER") == "1" and fin_s and Path(out).exists():   # E538: own time, the router above already ended fin_s early
        info["own_finisher"] = _own_finish(out, inp, budget_s, cap_s=fin_s)
        snaps.snap(out, "own_finisher")
    if os.environ.get("PCB_OWN_FINISHER") == "1" and _after and not fin_s and Path(out).exists():''')
s = s.replace('''_after = os.environ.get("PCB_FINISHER_ORDER") == "after"   #''', '''_after = os.environ.get("PCB_FINISHER_ORDER") == "after" and not fin_s   #''')
s = s.replace('''and Path(out).exists() and not _after:   # E252''', '''and Path(out).exists() and not _after and not fin_s:   # E252''')
s = s.replace("_FIN_SLICE = 0.12\n", "_FIN_SLICE = 0.12\n_FIN_STATIC_SHARE, _FIN_STATIC_CAP_S, _FIN_STATIC_MIN_S = 0.02, 120.0, 20.0   # E538: replay used 42-44 s on Aleste (budget ~3700-4400 s)\n")
p.write_text(s)
