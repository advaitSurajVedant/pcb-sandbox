p = "router/search/place_search.py"
s = open(p).read()
a = s.index("    def open_step(base)")
b = s.index("    rest = list(settings)\n    first")
new_step = '''    def open_prepare(base, r0) -> list[str]:   # v7: variants that move parts off the pads of the open connections
        left = end - time.monotonic()
        est = r0["route_s"]
        if left < OPEN_FIT * est + vlongest:   # a variant is routed like its base: needs about as long
            log["open_moves"] = {"status": "no time", "left_s": round(left, 1), "route_s": est}
            return []
        rp = str(wd / base / "routed.kicad_pcb")
        legal = getattr(value_fn, "legal", {}).get(rp, rp)
        mk = open_fn or open_moves.make_variants
        try:
            vs = mk(inp, byname[base], fixed, legal, wd, p0)
        except Exception as ex:   # a failed helper never costs the answer already chosen
            log["open_moves"] = {"status": "error", "error": repr(ex)[:200]}
            return []
        log["open_moves"] = {"status": "ok", "base": base, "left_s": round(left, 1),
                             "variants": [n for n, _ in vs]}
        names = []
        for n, pth in vs:
            e = {"setting": n, "sha256": sha(pth)}
            entries[n] = e
            order.append(n)
            if e["sha256"] in seen:
                e["status"] = "same placement as " + seen[e["sha256"]]
                continue
            seen[e["sha256"]] = n
            byname[n] = pth
            names.append(n)
        return names

'''
s = s[:a] + new_step + s[b:]
old = s[s.index("        results = {}\n        if len(first) == 1:"):s.index("        v0 = results[STATE0[0]][\"value\"]")]
new = '''        results = {}
        extra: list[str] = []
        if len(first) == 1 and not open_moves:
            results[STATE0[0]] = go(STATE0[0])
        else:
            with ThreadPoolExecutor(len(first) + (open_moves_max if open_moves else 0)) as pool:
                futs = {nm: pool.submit(go, nm) for nm in first}
                if open_moves:   # variants start as soon as state 0 is routed, beside the other trials
                    r0 = futs[STATE0[0]].result()
                    if r0["value"] is not None and not _complete(r0["value"]):
                        extra = open_prepare(STATE0[0], r0)
                        futs.update({nm: pool.submit(go, nm) for nm in extra})
                results = {nm: f.result() for nm, f in futs.items()}
        for nm in first + extra:
            record(nm, results[nm])
'''
s = s.replace(old, new)
s = s.replace('''        for nm in first:
            record(nm, results[nm])
        v0''', '''        v0''')
s = s.replace('''        for nm in first[1:]:
            consider(nm, results[nm]["value"])''', '''        for nm in first[1:] + extra:
            consider(nm, results[nm]["value"])''')
s = s.replace('''    if open_moves and not _complete(best_val) and best_val is not None:
        open_step(best_name)
''', '')
s = s.replace("PLACER_BUDGET_S = 300.0\n", "PLACER_BUDGET_S = 300.0\nOPEN_FIT = 0.5           # v7: open-move variants start if the time left covers this share of the base's route\nopen_moves_max = open_moves.MAX_VARIANTS\n", 1)
open(p, "w").write(s)
