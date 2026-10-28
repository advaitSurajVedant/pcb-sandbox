p = "router/fr_keepout/last_pass.py"
s = open(p).read()
s = s.replace('''    return reroute.gate_score(r, r["unconnected"]), r["report"]''', '''    bt = {t: (v.get("error", 0) + v.get("errors", 0)) for t, v in (r.get("by_type") or {}).items() if isinstance(v, dict)}
    return reroute.gate_score(r, r["unconnected"]), r["report"], bt''')
s = s.replace("best, report = _score(out, inp)\n    info", "best, report, best_bt = _score(out, inp)\n    rejects: list = []\n    no_path_set: set = set()\n    info")
s = s.replace('''        todo = [c for c in fallback.connections(report) if (c[1], c[2]) not in tried]''', '''        todo = [c for c in fallback.connections_pos(report) if (c[1], c[2]) not in tried and (c[1], c[2]) not in no_path_set]
        todo.sort(key=lambda c: abs(c[3][0] - c[4][0]) + abs(c[3][1] - c[4][1]))
        todo = [c[:3] for c in todo]''')
s = s.replace('''                info["no_path"] += 1
                continue''', '''                info["no_path"] += 1
                no_path_set.add((ua, ub))
                continue''')
s = s.replace('''            sc, rep = _score(cand, inp)''', '''            sc, rep, bt = _score(cand, inp)''')
s = s.replace('''            if sc < best:
                cand.replace(out)
                best, report = sc, rep''', '''            if sc[0] <= best[0] and sc[2] <= best[2] and sc[1] < best[1]:   # strict: shorts, errors never rise
                cand.replace(out)
                best, report, best_bt = sc, rep, bt''')
s = s.replace('''                info["gate_rejected"] += 1''', '''                info["gate_rejected"] += 1
                rejects.append({"net": net, "score": list(sc), "added": {t: n - best_bt.get(t, 0) for t, n in bt.items() if n > best_bt.get(t, 0)}})''')
s = s.replace('''    info["after"] = best''', '''    info["rejects"] = rejects
    info["after"] = best''')
s = s.replace("kept only if the gate score (shorts, unconnected, errors) improves", "kept only if shorts and errors do not rise and unconnected falls")
open(p, "w").write(s)
