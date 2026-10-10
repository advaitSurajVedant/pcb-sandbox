"""pcb-j8g: where the frozen router's 300 s go on dev-v2, from the 3 stored e6 A/A runs (nothing routed).
Reads runs/eval/fr-keepout@v21-e6-aa{1,2,3}/dev-v2 (read-only); writes runs/builder/frozen-time-budget/{rows.jsonl,report.md}.
Informational; counts on no line."""
import os
os.sched_setaffinity(0, set(list(range(8, 16)) + list(range(24, 32))))
import json
import re
import statistics as st
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs/builder/frozen-time-budget"
RUNS = ["aa1", "aa2", "aa3"]
PHASES = ["pass1", "reroute", "stitch", "fallback", "cleanup"]
FIN = re.compile(r"finished with state: (\w+) \(elapsed: ([^)]*?)(?:, finished|\))")


def elapsed_s(txt):
    t = 0.0
    for n, u in re.findall(r"([\d.]+) (hour|minute|second)", txt):
        t += float(n) * {"hour": 3600, "minute": 60, "second": 1}[u]
    return t


def fr_end(path):
    try:
        m = FIN.search(Path(path).read_text(errors="replace"))
    except OSError:
        return None
    return (m.group(1), elapsed_s(m.group(2))) if m else None


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(st.median(xs), 1) if xs else None


def row_for(run, board, res):
    d = ROOT / f"runs/eval/fr-keepout@v21-e6-{run}/dev-v2/{board}/s0"
    r = {"board": board, "run": run}
    t = res.get("tiers", {})
    det = t.get("detail", {}) or {}
    u = det.get("unconnected_legal")
    r.update(complete=t.get("T2_legal_completion") == 1, T2=t.get("T2_legal_completion"), required=det.get("required"),
             unconnected=u, unconnected_is_number=isinstance(u, (int, float)), deleted_copper=det.get("deleted_copper"))
    try:
        c = json.loads((d / "candidate.log").read_text().strip().splitlines()[-1])
        cpu = json.loads((d / "cpu.json").read_text())
    except (OSError, ValueError, IndexError) as e:
        r["error"] = f"candidate.log/cpu.json unreadable: {type(e).__name__}"
        return r
    r.update(total_s=c.get("total_s"), wall_s=cpu.get("wall_s"), cpu_s=cpu.get("cpu_s"),
             load_start=(cpu.get("load_start") or [None])[0], freerouting_exit=c.get("freerouting_exit"))
    fb, rr, stc = c.get("fallback"), c.get("reroute"), c.get("stitch")
    r["end_left_s"] = fb.get("end_left_s") if fb else None
    ph = {}
    fe = fr_end(d / "fr-work/freerouting.log")
    ff = c.get("fr_final") or {}
    jt = c.get("job_timeout_s")
    ph["pass1"] = {"s": fe[1] if fe else None, "before": None, "after": ff.get("unrouted"), "state": fe[0] if fe else None,
                   "job_timeout_s": jt, "violations": ff.get("violations"),
                   "ended_by": (None if not fe or jt is None else ("own" if fe[1] < jt - 5 else "timeout"))}
    ph["reroute"] = ({"s": rr.get("s"), "before": rr["before"][1] if rr.get("before") else None,
                      "after": rr["after"][1] if rr.get("after") else None,
                      "fr_s": sum(x[1] for x in map(fr_end, sorted((d / "fr-work").glob("freerouting2-*.log"))) if x) or None}
                     if rr else None)
    ph["stitch"] = ({"s": None, "before": stc.get("before"), "after": stc.get("after")} if stc else None)
    if fb:
        bs = [b.get("s") for b in fb.get("batches", []) if b.get("s") is not None]
        ph["fallback"] = {"s": round(sum(bs), 2) if bs else None, "before": fb["before"][1] if fb.get("before") else None,
                          "after": fb["after"][1] if fb.get("after") else None}
        cl = fb.get("cleanup")
        ph["cleanup"] = {"s": cl.get("s"), "before": None, "after": None, "deleted": cl.get("deleted")} if cl else None
    else:
        ph["fallback"] = ph["cleanup"] = None
    r["phases"] = ph
    last = "pass1"
    for p in ("reroute", "stitch", "fallback"):
        x = ph[p]
        if x and x["before"] is not None and x["after"] is not None and x["after"] < x["before"]:
            last = p
    r["last_gain_phase"] = last
    if last == "pass1":
        r["last_gain_end_s"] = ph["pass1"]["s"]   # Freerouting's own elapsed (excludes DSN export, import)
    elif last == "fallback" and c.get("total_s") is not None:
        r["last_gain_end_s"] = round(c["total_s"] - ((ph["cleanup"] or {}).get("s") or 0), 2)  # total minus cleanup
    else:
        r["last_gain_end_s"] = None   # no log gives the end second of this phase
    return r


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for run in RUNS:
        p = ROOT / f"runs/eval/fr-keepout@v21-e6-{run}/dev-v2/results.jsonl"
        for line in p.read_text().splitlines():
            if line.strip():
                res = json.loads(line)
                rows.append(row_for(run, res["board"], res))
    (OUT / "rows.jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows))
    by = {}
    for r in rows:
        by.setdefault(r["board"], {})[r["run"]] = r
    inc = sorted(b for b, rs in by.items() if any(not x["complete"] for x in rs.values()))
    L = []
    P = L.append
    nerr = [r for r in rows if "error" in r]
    P("# frozen router (fr-keepout@v21 f5d8428) time budget, e6 A/A aa1-aa3, dev-v2. INFORMATIONAL, counts on no line")
    P("Triples read from code: reroute.before/after, rounds[].score and fallback.before/after are (shorts, unconnected, "
      "DRC errors) = reroute.gate_score; stitch.before/after is the unconnected count alone (an int). Lead's reading holds. pass1 after = Freerouting's own unrouted count, NOT comparable with the DRC counts of later phases (NRC2016 aa1: 3 vs 42).")
    P(f"rows: {len(rows)} board runs ({len(by)} boards x 3), error rows {len(nerr)}; unconnected_legal is a number in "
      f"{sum(r['unconnected_is_number'] for r in rows)}/{len(rows)} rows. Complete (T2=1): {sum(r['complete'] for r in rows)}/{len(rows)}.")
    P(f"Seconds: pass1 = Freerouting's own elapsed (freerouting.log); reroute = reroute.s; stitch = not logged (null); "
      f"fallback = sum of batches[].s; cleanup = cleanup.s. Boards incomplete in >=1 run: {len(inc)}/{len(by)}:")
    P(", ".join(b.replace("pcbench__", "").replace("kitspace_", "k_") for b in inc))
    # a
    a3, a12 = [], []
    for b in inc:
        n = sum(1 for x in by[b].values() if (x["phases"]["pass1"]["ended_by"] == "own" and (x["phases"]["pass1"]["after"] or 0) > 0)
                if "phases" in x)
        (a3 if n == 3 else a12 if n else []).append((b, [(x["phases"]["pass1"]["after"], x["phases"]["pass1"]["violations"])
                                                        for x in by[b].values() if "phases" in x]))
    P(f"a. pass 1 ended by itself with connections left: 3 of 3 runs on {len(a3)}/{len(inc)} boards, 1-2 of 3 on {len(a12)}/{len(inc)}.")
    for tag, lst in (("3/3", a3), ("1-2/3", a12)):
        if lst:
            P(f"   {tag}: " + "; ".join(f"{b[9:30]} {v[0][0]}u/{v[0][1]}v" for b, v in lst))
    # b
    P("b. seconds in phases that lowered the count by 0 (over all board runs of incomplete boards; known before/after only):")
    for p in ("reroute", "stitch", "fallback"):
        xs = [r["phases"][p] for b in inc for r in by[b].values() if r.get("phases", {}).get(p)
              and r["phases"][p]["before"] is not None and r["phases"][p]["after"] == r["phases"][p]["before"]]
        ran = sum(1 for b in inc for r in by[b].values() if r.get("phases", {}).get(p))
        ss = [x["s"] for x in xs if x["s"] is not None]
        P(f"   {p}: 0-gain runs {len(xs)}/{ran} ran; seconds known for {len(ss)}; sum {round(sum(ss),1)} s, median {med(ss)} s")
    P("   pass1: no before count logged; cleanup: no count logged (deleted copper only).")
    # c
    el = [r["end_left_s"] for r in rows if r.get("end_left_s") is not None]
    P(f"c. end_left_s >= 30 s: {sum(1 for x in el if x >= 30)}/{len(el)} board runs with a fallback key "
      f"({len(rows)-len(el)} lack it); median unused {med(el)} s. Among incomplete boards' runs: "
      f"{sum(1 for b in inc for r in by[b].values() if (r.get('end_left_s') or 0) >= 30)}/{sum(1 for b in inc for r in by[b].values() if r.get('end_left_s') is not None)}.")
    # d
    P("d. per incomplete board: median last_gain_end_s / median total_s / gap  (phase of last gain per run):")
    for b in inc:
        rs = [x for x in by[b].values() if "phases" in x]
        lg, tt = med([x.get("last_gain_end_s") for x in rs]), med([x.get("total_s") for x in rs])
        gap = round(tt - lg, 1) if lg is not None and tt is not None else None
        P(f"   {b[9:36]:27} {lg} / {tt} / {gap}  {[x['last_gain_phase'] for x in rs]}")
    # e
    P("e. boards whose unconnected count differs between runs: first phase whose before/after differ; load_start/wall_s/cpu_s:")
    ne = 0
    for b in sorted(by):
        rs = [by[b][k] for k in RUNS if k in by[b]]
        if len({x["unconnected"] for x in rs}) < 2:
            continue
        ne += 1
        first = "logs equal, rows differ"
        for p in PHASES:
            sig = {json.dumps([(x.get("phases", {}).get(p) or {}).get(k) for k in ("before", "after")]) for x in rs}
            if len(sig) > 1:
                first = p
                break
        P(f"   {b[9:36]:27} u={[x['unconnected'] for x in rs]} first={first} load={[x.get('load_start') for x in rs]} "
          f"wall={[x.get('wall_s') for x in rs]} cpu={[x.get('cpu_s') for x in rs]}")
    P(f"   boards that differ: {ne}/{len(by)}")
    P("f. wavegen and NRC2016, 3 rows each: see runs/builder/frozen-time-budget/f_rows.txt")
    f = []
    for b in sorted(by):
        if "wavegen" in b or "NRC2016" in b:
            for k in RUNS:
                x = by[b][k]
                f.append(json.dumps({kk: vv for kk, vv in x.items()}))
    (OUT / "f_rows.txt").write_text("\n".join(f) + "\n")
    P("not measured: why Freerouting ends pass 1 by itself with connections left; stitch seconds (not logged); the end second of "
      "reroute (no log gives it); pass1 before-count; seconds outside the five phases (legalize, import, DRC).")
    (OUT / "report.md").write_text("\n".join(L) + "\n")
    print("\n".join(L)[:1800])


main()
