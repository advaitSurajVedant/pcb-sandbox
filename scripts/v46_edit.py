p="router/fr_keepout/__main__.py"
s=open(p).read()
old="""                dangling.clean(out, rules, rules, t0 + budget_s - 3.0, keep_connected=DANGLING_KEEP)
                sc = reroute._score(out, rules, work)
"""
new="""                dangling.clean(out, rules, rules, t0 + budget_s - 3.0, keep_connected=DANGLING_KEEP)
                if DANGLING_TRIM:  # pcb-vmu9 (v46): the same overhang trim as the first try
                    from router.fr_keepout import trim
                    rec["trim"] = tr = trim.trim_overhang(out, rules, rules, t0 + budget_s - 3.0)
                    print("dangling-trim (post-retry %d): found=%d trimmed=%d opens before/after=%s/%s" % (
                        k, tr["found"], tr["trimmed"], tr["opens_before"], tr["opens_after"]),
                        file=sys.stderr, flush=True)
                sc = reroute._score(out, rules, work)
"""
assert s.count(old)==1
open(p,"w").write(s.replace(old,new))
