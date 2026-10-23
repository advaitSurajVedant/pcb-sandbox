p='router/bundle_core/__main__.py'
t=open(p).read()
t=t.replace('''    from eval import drc, metrics
    from router.fr_keepout import reroute
    left = budget''','''    left = budget''')
t=t.replace('''    r = drc.run(dst, rules_from=src, severity_overrides=metrics.POLICY, return_report=True)
    opens = yielding.open_pairs(r["report"])
''','''    sc0 = _score(dst, src)
    opens = [(tuple(a), tuple(b)) for a, b in sc0["opens"]]
''')
t=t.replace('''    s0 = reroute._score(dst, src)
    s1 = reroute._score(out2, src)
''','''    s0 = sc0["score"]
    s1 = _score(out2, src)["score"]
''')
t=t.replace('''def yield_pass(''','''def _score(path, src):
    r = subprocess.run(["uv", "run", "python", "-m", "router.bundle_core.score_cli", str(path), str(src)],
                       capture_output=True, text=True, timeout=400)
    return json.loads(r.stdout.strip().splitlines()[-1])


def yield_pass(''',1)
open(p,'w').write(t)
