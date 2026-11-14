p = "router/fr_keepout/__main__.py"
s = open(p).read()


def rep(a, b, before=True):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, (b + a) if before else b, 1)


s = s.replace("from router.fr_keepout import e143_settings,", "from router.fr_keepout import ceil_split, e143_settings,", 1)
rep('''    if _E190_RESERVE_S:
        print(''',
    '''    if ceil_split.enabled(budget_s):   # E536: the freed Freerouting + reroute seconds join e190's reserve (pour keeps its slot, it starts earlier)
        _E190_RESERVE_S = ceil_split.e190_reserve_s(budget_s, base.plan(budget_s, 0.0)[1])
        print("e536: ceil split on, e190 reserve %.0f s" % _E190_RESERVE_S, file=sys.stderr, flush=True)
''')
rep('''    info["freerouting_cap_s"], info["job_timeout_s"] = round(left, 1), job_timeout
''',
    '''    if ceil_split.enabled(budget_s) and job_timeout >= 5:   # E536: Freerouting stops at the end of its last full pass
        job_timeout = ceil_split.fr_job_s(budget_s, job_timeout)
        left = min(left, job_timeout + max(10.0, 0.02 * job_timeout))
        info["e536_fr_job_s"] = job_timeout
''')
rep('''            elif REROUTE and e105.skip_reroute(budget_s) and not rolled:''',
    '''            elif REROUTE and ceil_split.enabled(budget_s) and not rolled:
                info["reroute"] = {"skipped": "E536: ceil split"}
''')
rep('''    end = t0 + budget_s - FALLBACK_MARGIN_S
    return end - 0.5 * (end - time.monotonic()) if LEARNED_VIAS else end''',
    '''    end = t0 + budget_s - FALLBACK_MARGIN_S
    if ceil_split.enabled(budget_s):   # E536: capped at fallback's v70 seconds so it cannot take the freed time
        end = min(end, time.monotonic() + ceil_split.fallback_cap_s(budget_s))
    return end - 0.5 * (end - time.monotonic()) if LEARNED_VIAS else end''', before=False)
open(p, "w").write(s)
