"""pcb-9f4t: the line_gain verdict under evaluator e10 for a router-line version's 3 runs of an rs suite against the
line's best's ONE run (the bar: program.md "a screen gain is confirmed by the candidate's own 2 more runs"; the bar's
1 run stands for every run). Inputs come from a cfg file; a next verdict is a new cfg, never a copy of this tool.

RULES (written 2026-10-22 00:45 PDT, cycle 20261022-002729-c1, after r3's job ended and before any row of r3 was
read by the Referee (the lead's informational peek is not an input). Rule source: program.md "Plateau and pivot
rules" (lines 100-102), the bead pcb-9f4t, and scoreboard/tools/e9_dev_gain.py and screen_e10.py, whose definitions
this tool keeps word for word where they apply. A change is a new tool, never an edit):
  identity   every run (bar + 3 candidate runs) passes e10_tables.check_identity (meta evaluator e10, meta suite = cfg
             suite, the run tree holds e10's content, the main tree passes the e10 guard or the e11 amendment
             _e11_live). The bar's rows sha256 = cfg bar_rows_sha256 (the published bar table's). Each candidate
             run's meta spec command = the bar's command + exactly cfg new_switches (other words identical, in order).
             The first candidate run is the screened one: its rows sha256 = the screen report's (cfg screen). Every
             rows sha256 is recorded before anything is tallied. Any problem: no verdict, no files.
  board set  e9_tables.tally on each run (the suite file's boards, one row each; missing/extra/repeated = problem).
  clean      e9_tables.is_clean AND not e9_tables.censored (a time-capped row is never clean; listed). A = the bar's
             clean set (1 run = every run of the bar); C = boards clean in EVERY candidate run. Size band per board
             from the suite file (small <= 120 pads, medium 121-250, large > 250).
  gained     C - A; lost = A - C (a board clean in the bar's run and unclean in ANY candidate run is lost); per band.
             "noise" beside a lost board when its clean status differs between cfg e9 runs of the bar's version; it
             still counts as lost.
  T0/T1      added = boards where, in ANY candidate run, the row has T0_integrity_ok not True while the bar's is True,
             or T1_shorts > 0 or None while the bar's is 0 (screen_e10's new T0/T1, applied per run).
  mean T2    the evaluator's rule (tally mean_T2: None as 0, over all boards); change = the candidate's mean of its 3
             run means minus the bar's run mean; floor -0.005 (+1e-9 for rounding).
  verdict    line_gain yes iff no board lost AND no T0/T1 added AND change >= floor AND (|C| - |A| >= 2 OR
             (large boards in C) - (large boards in A) >= 1). Else no, each failed condition named. The structure /
             layout numbers decide nothing (the owner's answer of 2026-10-21, option (a): shown for every board,
             clean boards decide everything), so program.md's "equal clean, structure better" way is not applied;
             the four e10 layout numbers on the boards in A & C are shown beside, never a condition.
  re-run     none: r2 and r3 are the confirmation (the brief's "at most one confirmation re-run of the boards that
             changed" is spent by them). No board is run a 4th time.
  beside     per run clean counts per band; candidate flips (clean in some candidate runs, not all; per run facts);
             censored and cap-flagged per run; wall and CPU per run from cfg records.
  scope      the verdict only. A yes makes the candidate the line's best on this release and suite; under the
             provisional-champion rule (program.md, Promotion) it becomes the line's champion marked provisional,
             written by a separate champion step, not by this tool.

Usage: gain_e10.py CFG.json   writes cfg out + .json/.md; prints one JSON line (ok, problems, verdict, counts).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from e9_tables import LAYOUT, censored, fmt, is_clean, manifest, read_run, tally  # noqa: E402
from e10_tables import check_identity, facts  # noqa: E402

T2_FLOOR = -0.005
BANDS = ("small", "medium", "large")


def _p(d: str) -> Path:
    return Path(d) if Path(d).is_absolute() else ROOT / d


def clean_set(rows: list[dict]) -> set[str]:
    return {r["board"] for r in rows if is_clean("dev", r) and not censored("dev", r)}


def new01(bar_row: dict, row: dict) -> bool:
    xb, xc = bar_row.get("tiers") or {}, row.get("tiers") or {}
    t0 = xb.get("T0_integrity_ok") is True and xc.get("T0_integrity_ok") is not True
    t1 = xb.get("T1_shorts") == 0 and (xc.get("T1_shorts") is None or xc["T1_shorts"] > 0)
    return t0 or t1


def lay(row: dict, k: str):
    v = (((((row.get("tiers") or {}).get("detail") or {}).get("layout")) or {}).get("version") or {}).get(k)
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def decide(bar: list[dict], cands: list[list[dict]], man: dict, e9: list[list[dict]]) -> dict:
    """The verdict from rows already identity-checked (see RULES)."""
    tb = tally("dev", bar, man)
    tcs = [tally("dev", rs, man) for rs in cands]
    probs = [f"bar: {p}" for p in tb.get("problems", [])]
    for i, t in enumerate(tcs):
        probs += [f"cand {i + 1}: {p}" for p in t.get("problems", [])]
    if len(cands) != 3:
        probs.append(f"{len(cands)} candidate runs, need 3")
    if probs:
        return {"problems": probs}
    band = {b["id"]: b["band"] for b in man["boards"]}
    A = clean_set(bar)
    sets = [clean_set(rs) for rs in cands]
    C = set.intersection(*sets)
    byb = {r["board"]: r for r in bar}
    byc = [{r["board"]: r for r in rs} for rs in cands]
    e9sets = [clean_set(rs) for rs in e9]
    lost = []
    for b in sorted(A - C):
        n9 = sum(b in s for s in e9sets)
        lost.append({"board": b, "band": band[b], "cand": [facts(c[b]) | {"clean": b in s} for c, s in zip(byc, sets)],
                     "e9_clean_runs": f"{n9} of {len(e9sets)}", "noise": 0 < n9 < len(e9sets)})
    added = sorted(b for b in byb if any(new01(byb[b], c[b]) for c in byc))
    mb = tb["mean_T2"]
    mcs = [t["mean_T2"] for t in tcs]
    mc = sum(mcs) / len(mcs)
    dT2 = mc - mb
    large = lambda s: sum(1 for b in s if band[b] == "large")  # noqa: E731
    conds = {"none_lost": not lost, "no_T0_T1_added": not added, "mean_T2": dT2 >= T2_FLOOR - 1e-9,
             "more_clean": (len(C) - len(A) >= 2) or (large(C) - large(A) >= 1)}
    why = []
    if not conds["none_lost"]:
        why.append(f"lost {len(lost)} of the {len(A)} boards clean in the bar's run")
    if not conds["no_T0_T1_added"]:
        why.append(f"T0/T1 failures added on {len(added)} boards")
    if not conds["mean_T2"]:
        why.append(f"mean T2 change {dT2:+.6f} below {T2_FLOOR}")
    if not conds["more_clean"]:
        why.append(f"clean change {len(C) - len(A):+d} (needs +2) and large change {large(C) - large(A):+d} "
                   "(needs +1)")
    ok = all(conds.values())
    rule = ("program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar's 1 run: "
            + (("2 more boards clean in every run" if len(C) - len(A) >= 2 else "1 more large board clean in every run")
               + ", with no board lost, no T0/T1 added, mean T2 within 0.005" if ok else "; ".join(why))
            + f"; clean in every run {len(C)} vs {len(A)} ({len(C) - len(A):+d}), large {large(C) - large(A):+d}, "
              f"lost {len(lost)}, T0/T1 added {len(added)}, mean T2 {dT2:+.6f}")
    flips = {b: {"band": band[b], "cand": [facts(c[b]) | {"clean": b in s} for c, s in zip(byc, sets)],
                 "bar_clean": b in A} for b in sorted(set.union(*sets) - C)}
    both = sorted(A & C)
    layout = {}
    for k in LAYOUT:
        xs = []
        for b in both:
            cv = [lay(c[b], k) for c in byc]
            bv = lay(byb[b], k)
            if bv is not None and all(v is not None for v in cv):
                xs.append((sum(v for v in cv if v is not None) / len(cv), bv))
        layout[k] = {"n": len(xs), "bar": round(sum(v for _, v in xs) / len(xs), 6) if xs else None,
                     "cand": round(sum(c for c, _ in xs) / len(xs), 6) if xs else None}
    bands = {bd: {"bar": sum(band[b] == bd for b in A), "cand_every_run": sum(band[b] == bd for b in C),
                  "cand_per_run": [sum(band[b] == bd for b in s) for s in sets],
                  "gained": [b for b in sorted(C - A) if band[b] == bd],
                  "lost": [b for b in sorted(A - C) if band[b] == bd]} for bd in BANDS}
    return {"verdict": "yes" if ok else "no", "rule": rule, "conditions": conds,
            "failed": [k for k, v in conds.items() if not v],
            "clean": {"bar": len(A), "cand_every_run": len(C), "cand_per_run": [len(s) for s in sets]},
            "bands": bands, "gained": sorted(C - A), "lost": lost, "added_T0_T1": added,
            "mean_T2": {"bar": round(mb, 6), "cand_runs": [round(m, 6) for m in mcs], "cand_mean_of_3": round(mc, 6),
                        "change": round(dT2, 6)},
            "flips": flips, "layout_beside": {"boards": len(both), **layout},
            "censored": {"bar": tb["censored"], "cand": [t["censored"] for t in tcs]},
            "cap_flagged": {"bar": tb["cap_flagged"], "cand": [t["cap_flagged"] for t in tcs]},
            "counted_errors": {"bar": tb["counted_errors"], "cand": [t["counted_errors"] for t in tcs]}}


def markdown(cfg: dict, res: dict, ids: dict, n: int) -> str:
    b, m = res["bands"], res["mean_T2"]
    out = [f"# line_gain: {cfg['cand_name']} vs the line's best {cfg['bar_name']} ({cfg['suite']}, e10; 3 runs "
           "against the bar's 1 run)", "",
           f"Verdict: **{res['verdict']}** ({res['rule']}).", "",
           "| | small | medium | large | clean | mean T2 |", "|---|---|---|---|---|---|",
           f"| {cfg['bar_name']} (bar, 1 run) | {b['small']['bar']} | {b['medium']['bar']} | {b['large']['bar']} | "
           f"{res['clean']['bar']} of {n} | {fmt(m['bar'])} |",
           f"| {cfg['cand_name']}, clean in every run of 3 | {b['small']['cand_every_run']} | "
           f"{b['medium']['cand_every_run']} | {b['large']['cand_every_run']} | {res['clean']['cand_every_run']} of {n}"
           f" | {fmt(m['cand_mean_of_3'])} (mean of 3) |", "",
           f"Clean per candidate run: {res['clean']['cand_per_run']}; mean T2 per run: {m['cand_runs']}; change "
           f"{m['change']:+.6f} (floor {T2_FLOOR}).",
           f"Gained ({len(res['gained'])}): {', '.join(res['gained']) or 'none'}.",
           f"Lost ({len(res['lost'])}): " + (", ".join(f"{x['board']} ({x['band']}"
                                                       + (", noise" if x["noise"] else "") + ")"
                                                       for x in res["lost"]) or "none") + ".",
           f"T0/T1 failures added: {', '.join(res['added_T0_T1']) or 'none'}. Censored (time cap) per candidate run: "
           f"{[len(x) for x in res['censored']['cand']]}; cap-flagged DRC reports per run: "
           f"{[len(x) for x in res['cap_flagged']['cand']]}.", "",
           "Boards clean in some candidate runs, not all (per run: clean, opens, counted errors, status):", ""]
    for x, v in res["flips"].items():
        out.append(f"- {x} ({v['band']}): " + "; ".join(f"{c['clean']}, {c['opens']}, {c['T3']}, {c['status']}"
                                                       for c in v["cand"]) + f"; bar clean {v['bar_clean']}")
    if not res["flips"]:
        out.append("- none")
    lb = res["layout_beside"]
    out += ["", f"Layout numbers beside (decide nothing), over the {lb['boards']} boards clean in the bar and in every "
            "candidate run (candidate = mean of its 3 runs):", "", "| number | n | bar | cand |", "|---|---|---|---|"]
    out += [f"| {k} | {lb[k]['n']} | {fmt(lb[k]['bar'])} | {fmt(lb[k]['cand'])} |" for k in LAYOUT]
    out += ["", "Runs: " + "; ".join(f"{k} {v}" for k, v in ids.items()) + ".", "",
            f"line_gain: {res['verdict']}, rule: {res['rule']}, vs: {cfg['bar_name']}", "",
            "Rules: scoreboard/tools/gain_e10.py docstring. Rows sha256, records, per-board facts: the .json beside.",
            ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print((__doc__ or "").split("Usage:")[-1].strip())
        return 2
    cfg = json.loads(_p(argv[0]).read_text())
    man = manifest(cfg["suite"])
    probs, runs = [], {}
    for side, d in [("bar", cfg["bar"])] + [(f"cand{i + 1}", x) for i, x in enumerate(cfg["cand"])]:
        kind, rows, meta, sha = read_run(_p(d))
        tree, pr = check_identity(kind, meta, cfg["suite"], None)
        if kind != "dev":
            pr.append(f"kind {kind}, not dev")
        probs += [f"{side}: {p}" for p in pr]
        runs[side] = {"dir": d, "rows_sha256": sha, "tree": tree, "rows": rows, "meta": meta,
                      "id": meta.get("candidate") or _p(d).parent.name}
    if runs["bar"]["rows_sha256"] != cfg["bar_rows_sha256"]:
        probs.append("bar rows sha256 differs from the published bar table's")
    cb = ((runs["bar"]["meta"].get("spec") or {}).get("command")) or []
    for i in range(len(cfg["cand"])):
        cc = ((runs[f"cand{i + 1}"]["meta"].get("spec") or {}).get("command")) or []
        if not cb or cc != cb + list(cfg["new_switches"]):
            probs.append(f"cand{i + 1} command is not the bar's + {cfg['new_switches']}")
    scr = json.loads(_p(cfg["screen"]).read_text())
    if (scr.get("runs") or {}).get("cand", {}).get("rows_sha256") != runs.get("cand1", {}).get("rows_sha256"):
        probs.append("first candidate run's rows sha256 differs from the screen report's")
    e9 = []
    for d in cfg.get("e9", []):
        _, rs, _, sha = read_run(_p(d))
        e9.append((d, rs, sha))
    res = {}
    if not probs:
        res = decide(runs["bar"]["rows"], [runs[f"cand{i + 1}"]["rows"] for i in range(len(cfg["cand"]))], man,
                     [rs for _, rs, _ in e9])
        probs += res.get("problems", [])
    if not probs:
        rec = {}
        for p in cfg.get("records", []):
            rr = json.loads(_p(p).read_text())
            rec |= {x["id"]: {k: x.get(k) for k in ("wall_s", "cpu_s", "load_start", "load_end", "censored", "rc")}
                    for x in rr.get("runs", [])}
        ids = {k: v["id"] for k, v in runs.items()}
        stem = _p(cfg["out"])
        stem.parent.mkdir(parents=True, exist_ok=True)
        rep = {"tool": "scoreboard/tools/gain_e10.py", "release": "e10", "cfg": cfg,
               "runs": {k: {x: v[x] for x in ("dir", "rows_sha256", "tree", "id")} for k, v in runs.items()},
               "e9": [{"dir": d, "rows_sha256": s} for d, _, s in e9], "record": rec,
               "line_gain": {"verdict": res["verdict"], "rule": res["rule"], "vs": cfg["bar_name"]},
               "re_run": "none: r2 and r3 are the confirmation", **res,
               "rules": (__doc__ or "").split("RULES", 1)[1].split("Usage:", 1)[0].strip()}
        stem.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
        stem.with_suffix(".md").write_text(markdown(cfg, res, ids, len(man["boards"])))
    print(json.dumps({"ok": not probs, "problems": probs[:5], "verdict": res.get("verdict"),
                      "clean": res.get("clean"), "failed": res.get("failed"),
                      "dT2": (res.get("mean_T2") or {}).get("change")}))
    return 0 if not probs else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
