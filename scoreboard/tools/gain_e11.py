"""pcb-16b5: the line_gain verdict under evaluator e11 for a router-line version's 3 e11 runs (the screened run 1 + its
2 confirm runs) against the line's best's THREE stored e10 runs (the bar). Inputs come from a cfg file; a next verdict
is a new cfg, never a copy or an edit of this tool.

RULES (written 2026-10-22 ~10:30 PDT, cycle 20261022-100351-c1, after the confirm job e11-v40-r23 was launched and
BEFORE any of its rows existed in the main tree or were read. Rule source: program.md "Plateau and pivot rules"
(lines 100-102: "at least 2 more boards clean in every run (or 1 more large board), makes no board that was clean in
every run unclean, adds no T0 or T1 failure, and its mean T2 falls by at most 0.005"), the bead pcb-16b5 ("line_gain
vs v37's 3 e10 runs by program.md's rule (clean in every run; flippers count nothing)"), and screen_e11.py /
gain_e10.py, whose definitions this tool keeps word for word where they apply. A change is a new tool):
  identity   each bar run passes e10_tables.check_identity and its rows sha256 = cfg bar_rows_sha256 (in order), as in
             screen_e11.py. Each candidate run passes screen_e11.check_e11 (meta evaluator e11, meta suite = cfg
             suite, its tree holds e11's content, the main tree's working files pass the e11 guard). The 3 bar
             commands are identical; every candidate run's meta spec command = the bar's + exactly cfg new_switches.
             The first candidate run is the screened one: its rows sha256 = the screen report's (cfg screen). Every
             rows sha256 is recorded before anything is tallied. Exactly 3 candidate runs. Any problem: no verdict,
             no files.
  why e10 rows stand under e11: as screen_e11.py (no tier changed for a board without an added pour; lead's ruling).
  board set  e9_tables.tally on each run (the suite file's boards, one row each; missing/extra/repeated = problem).
  clean      e9_tables.is_clean AND not e9_tables.censored (a time-capped row is never clean; listed as censored).
             E = boards clean in EVERY bar run; F = flippers (clean in some bar runs, not all); N = clean in none.
             |E| must equal cfg bar_clean_every and F must equal cfg flippers, else a problem, no verdict.
             C = boards clean in EVERY candidate run.
  gained     C & N (flippers count nothing: C & F is shown, never counted); per band.
  lost       E - C: a board clean in every bar run and unclean in ANY candidate run, with each run's facts. No
             excusal (the screen's excusal rule belongs to the screen word only; program.md has none).
  T0/T1      added = boards where, in ANY candidate run, the row has T0_integrity_ok not True while it is True in ANY
             bar run, or T1_shorts > 0 or None while T1_shorts == 0 in ANY bar run (screen_e11's rule, per run).
  mean T2    the evaluator's rule (tally mean_T2: None as 0, over all boards). Bar = mean of its 3 run means (must equal
             cfg bar_mean_T2 within 1e-6); candidate = mean of its 3 run means; change = candidate - bar; floor -0.005
             (+1e-9 for rounding).
  verdict    line_gain yes iff no board lost AND no T0/T1 added AND change >= floor AND (|gained| >= 2 OR large boards
             in gained >= 1). Else no, each failed condition named. Structure / layout numbers decide nothing (the
             owner's answer of 2026-10-21, option (a)).
  re-run     none: r2 and r3 are the confirmation (the brief's "at most one confirmation re-run" is spent by them).
  beside     per run clean counts per band; candidate flips (clean in some candidate runs, not all); censored and
             cap-flagged per run; added pours per run (count, passing the pour rule, flag as in screen_e11); wall and
             CPU per run from cfg records. None of these is a condition.
  scope      the verdict only. A yes makes the candidate the line's best on this release and suite (provisional
             champion under program.md, Promotion), written by a separate champion step; the evaluated.txt line is
             written by a separate step too.

Usage: gain_e11.py CFG.json   writes cfg out + .json/.md; prints one JSON line (ok, problems, verdict, counts).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from e9_tables import fmt, manifest, read_run, tally  # noqa: E402
from e10_tables import check_identity, facts  # noqa: E402
from screen_e11 import RELEASE, check_e11, clean_set, pours_of  # noqa: E402

T2_FLOOR = -0.005
BANDS = ("small", "medium", "large")


def _p(d: str) -> Path:
    return Path(d) if Path(d).is_absolute() else ROOT / d


def added01(bar_rows: list[dict], row: dict) -> bool:
    xc = row.get("tiers") or {}
    xbs = [(r.get("tiers") or {}) for r in bar_rows]
    t0 = any(x.get("T0_integrity_ok") is True for x in xbs) and xc.get("T0_integrity_ok") is not True
    t1 = any(x.get("T1_shorts") == 0 for x in xbs) and (xc.get("T1_shorts") is None or xc["T1_shorts"] > 0)
    return t0 or t1


def pour_facts(rows: list[dict]) -> dict:
    out = {}
    for r in rows:
        z = pours_of(r)
        if z:
            f = facts(r)
            flag = f["T0"] is not True or f["T1"] is None or (f["T1"] or 0) > 0 or (f["T3"] or 0) > 0
            out[r["board"]] = {"added": len(z), "pass_rule": sum(bool(x.get("ok")) for x in z), "flag": flag}
    return out


def decide(bars: list[list[dict]], cands: list[list[dict]], man: dict, cfg: dict) -> dict:
    """The verdict from rows already identity-checked (see RULES)."""
    tbs = [tally("dev", rs, man) for rs in bars]
    tcs = [tally("dev", rs, man) for rs in cands]
    probs = [f"bar r{i + 1}: {p}" for i, t in enumerate(tbs) for p in t.get("problems", [])]
    probs += [f"cand r{i + 1}: {p}" for i, t in enumerate(tcs) for p in t.get("problems", [])]
    if len(cands) != 3:
        probs.append(f"{len(cands)} candidate runs, need 3")
    if probs:
        return {"problems": probs}
    band = {b["id"]: b["band"] for b in man["boards"]}
    bsets = [clean_set(rs) for rs in bars]
    E, U = set.intersection(*bsets), set.union(*bsets)
    F, N = U - E, set(band) - U
    if len(E) != cfg["bar_clean_every"] or F != set(cfg["flippers"]):
        return {"problems": [f"bar sets differ from cfg: every {len(E)}, flippers {sorted(F)}"]}
    bar_mean = round(sum(t["mean_T2"] for t in tbs) / len(tbs), 6)
    if abs(bar_mean - cfg["bar_mean_T2"]) > 1e-6:
        return {"problems": [f"bar mean of run means {bar_mean} != cfg {cfg['bar_mean_T2']}"]}
    csets = [clean_set(rs) for rs in cands]
    C = set.intersection(*csets)
    byb = [{r["board"]: r for r in rs} for rs in bars]
    byc = [{r["board"]: r for r in rs} for rs in cands]
    gained = sorted(C & N)
    lost = [{"board": b, "band": band[b], "cand": [facts(c[b]) | {"clean": b in s} for c, s in zip(byc, csets)]}
            for b in sorted(E - C)]
    added = sorted(b for b in band if any(added01([m[b] for m in byb], c[b]) for c in byc))
    mcs = [t["mean_T2"] for t in tcs]
    mc = sum(mcs) / len(mcs)
    dT2 = mc - bar_mean
    n_large = sum(1 for b in gained if band[b] == "large")
    conds = {"none_lost": not lost, "no_T0_T1_added": not added, "mean_T2": dT2 >= T2_FLOOR - 1e-9,
             "more_clean": len(gained) >= 2 or n_large >= 1}
    why = []
    if not conds["none_lost"]:
        why.append(f"lost {len(lost)} of the {len(E)} boards clean in every bar run ({', '.join(x['board'] for x in lost)})")
    if not conds["no_T0_T1_added"]:
        why.append(f"T0/T1 failures added on {len(added)} boards")
    if not conds["mean_T2"]:
        why.append(f"mean T2 change {dT2:+.6f} below {T2_FLOOR}")
    if not conds["more_clean"]:
        why.append(f"gained {len(gained)} (needs 2) with {n_large} large (needs 1)")
    ok = all(conds.values())
    rule = ("program.md gain rule (Plateau and pivot rules), 3 candidate runs against the bar's 3 runs, flippers count "
            "nothing: " + (("2 more boards clean in every run" if len(gained) >= 2 else "1 more large board clean in "
                            "every run") + ", with no board lost, no T0/T1 added, mean T2 within 0.005" if ok
                           else "; ".join(why))
            + f"; clean in every run {len(C)} vs {len(E)} (gained {len(gained)}, large {n_large}; flippers clean in "
              f"every candidate run {len(C & F)}, not counted), lost {len(lost)}, T0/T1 added {len(added)}, "
              f"mean T2 {dT2:+.6f}")
    flips = {b: {"band": band[b], "cand": [facts(c[b]) | {"clean": b in s} for c, s in zip(byc, csets)],
                 "bar_clean_runs": sum(b in s for s in bsets)} for b in sorted(set.union(*csets) - C)}
    bands = {bd: {"bar_every": sum(band[b] == bd for b in E), "cand_every_run": sum(band[b] == bd for b in C),
                  "cand_per_run": [sum(band[b] == bd for b in s) for s in csets],
                  "gained": [b for b in gained if band[b] == bd],
                  "lost": [x["board"] for x in lost if x["band"] == bd]} for bd in BANDS}
    return {"verdict": "yes" if ok else "no", "rule": rule, "conditions": conds,
            "failed": [k for k, v in conds.items() if not v],
            "clean": {"bar_every": len(E), "bar_per_run": [len(s) for s in bsets], "cand_every_run": len(C),
                      "cand_per_run": [len(s) for s in csets]},
            "bands": bands, "gained": gained, "flippers": sorted(F), "flippers_clean_every_cand_run": sorted(C & F),
            "lost": lost, "added_T0_T1": added,
            "mean_T2": {"bar_mean_of_run_means": bar_mean, "cand_runs": [round(m, 6) for m in mcs],
                        "cand_mean_of_3": round(mc, 6), "change": round(dT2, 6)},
            "flips": flips, "pours_per_run": [pour_facts(rs) for rs in cands],
            "censored": {"bar": [t["censored"] for t in tbs], "cand": [t["censored"] for t in tcs]},
            "cap_flagged": {"bar": [t["cap_flagged"] for t in tbs], "cand": [t["cap_flagged"] for t in tcs]},
            "counted_errors": {"bar": [t["counted_errors"] for t in tbs], "cand": [t["counted_errors"] for t in tcs]}}


def markdown(cfg: dict, res: dict, ids: dict, n: int) -> str:
    b, m, c = res["bands"], res["mean_T2"], res["clean"]
    out = [f"# line_gain: {cfg['cand_name']} vs the line's best {cfg['bar_name']} ({cfg['suite']}; e11 candidate runs, "
           "e10 bar runs; 3 runs each)", "",
           f"Verdict: **{res['verdict']}** ({res['rule']}).", "",
           "| | small | medium | large | clean in every run | mean T2 |", "|---|---|---|---|---|---|",
           f"| {cfg['bar_name']} (bar) | {b['small']['bar_every']} | {b['medium']['bar_every']} | "
           f"{b['large']['bar_every']} | {c['bar_every']} of {n} | {fmt(m['bar_mean_of_run_means'])} (mean of 3) |",
           f"| {cfg['cand_name']} | {b['small']['cand_every_run']} | {b['medium']['cand_every_run']} | "
           f"{b['large']['cand_every_run']} | {c['cand_every_run']} of {n} | {fmt(m['cand_mean_of_3'])} (mean of 3) |",
           "", f"Clean per run: bar {c['bar_per_run']}, candidate {c['cand_per_run']}; candidate mean T2 per run "
           f"{m['cand_runs']}; change {m['change']:+.6f} (floor {T2_FLOOR}).",
           f"Gained ({len(res['gained'])}): {', '.join(res['gained']) or 'none'}. Bar flippers (count nothing): "
           f"{', '.join(res['flippers'])}; clean in every candidate run: "
           f"{', '.join(res['flippers_clean_every_cand_run']) or 'none'}.",
           f"Lost ({len(res['lost'])}): {', '.join(x['board'] + ' (' + x['band'] + ')' for x in res['lost']) or 'none'}.",
           f"T0/T1 failures added: {', '.join(res['added_T0_T1']) or 'none'}. Censored (time cap) per candidate run: "
           f"{[len(x) for x in res['censored']['cand']]}; cap-flagged DRC reports per run: "
           f"{[len(x) for x in res['cap_flagged']['cand']]}.", "",
           "Lost boards, per candidate run (clean, opens, counted errors, status):", ""]
    for x in res["lost"]:
        out.append(f"- {x['board']} ({x['band']}): " + "; ".join(f"{f['clean']}, {f['opens']}, {f['T3']}, {f['status']}"
                                                                for f in x["cand"]))
    if not res["lost"]:
        out.append("- none")
    out += ["", "Boards clean in some candidate runs, not all (per run: clean, opens, counted errors, status):", ""]
    for x, v in res["flips"].items():
        out.append(f"- {x} ({v['band']}): " + "; ".join(f"{f['clean']}, {f['opens']}, {f['T3']}, {f['status']}"
                                                       for f in v["cand"]) + f"; clean in {v['bar_clean_runs']} bar runs")
    if not res["flips"]:
        out.append("- none")
    out += ["", "Added pours per candidate run (board: added/passing the pour rule, flag):", ""]
    for i, pr in enumerate(res["pours_per_run"]):
        out.append(f"- r{i + 1}: " + (", ".join(f"{k} {v['added']}/{v['pass_rule']}" + (" FLAG" if v["flag"] else "")
                                               for k, v in sorted(pr.items())) or "none"))
    out += ["", "Runs: " + "; ".join(f"{k} {v}" for k, v in ids.items()) + ".", "",
            f"line_gain: {res['verdict']}, rule: {res['rule']}, vs: {cfg['bar_name']}", "",
            "Rules: scoreboard/tools/gain_e11.py docstring. Rows sha256, records, per-board facts: the .json beside.", ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print((__doc__ or "").split("Usage:")[-1].strip())
        return 2
    cfg = json.loads(_p(argv[0]).read_text())
    man = manifest(cfg["suite"])
    probs, runs, cmds = [], {}, []
    for i, d in enumerate(cfg["bar"]):
        kind, rows, meta, sha = read_run(_p(d))
        tree, pr = check_identity(kind, meta, cfg["suite"], None)
        if kind != "dev":
            pr.append(f"kind {kind}, not dev")
        if sha != cfg["bar_rows_sha256"][i]:
            pr.append("rows sha256 differs from the cfg's")
        probs += [f"bar r{i + 1}: {p}" for p in pr]
        runs[f"bar{i + 1}"] = {"dir": d, "rows_sha256": sha, "tree": tree, "rows": rows,
                               "id": meta.get("candidate") or _p(d).parent.name}
        cmds.append(((meta.get("spec") or {}).get("command")) or [])
    if len(cfg["cand"]) != 3:
        probs.append(f"{len(cfg['cand'])} candidate runs in the cfg, need 3")
    for i, d in enumerate(cfg["cand"]):
        kind, rows, meta, sha = read_run(_p(d))
        tree, pr = check_e11(meta, cfg["suite"])
        if kind != "dev":
            pr.append(f"kind {kind}, not dev")
        cc = ((meta.get("spec") or {}).get("command")) or []
        if not cmds[0] or cc != cmds[0] + list(cfg["new_switches"]):
            pr.append(f"command is not the bar's + {cfg['new_switches']}")
        probs += [f"cand r{i + 1}: {p}" for p in pr]
        runs[f"cand{i + 1}"] = {"dir": d, "rows_sha256": sha, "tree": tree, "rows": rows,
                                "id": meta.get("candidate") or _p(d).parent.name}
    if any(c != cmds[0] for c in cmds):
        probs.append("bar commands differ")
    scr = json.loads(_p(cfg["screen"]).read_text())
    if (scr.get("runs") or {}).get("cand", {}).get("rows_sha256") != runs.get("cand1", {}).get("rows_sha256"):
        probs.append("first candidate run's rows sha256 differs from the screen report's")
    res = {}
    if not probs:
        res = decide([runs[f"bar{i + 1}"]["rows"] for i in range(len(cfg["bar"]))],
                     [runs[f"cand{i + 1}"]["rows"] for i in range(len(cfg["cand"]))], man, cfg)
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
        rep = {"tool": "scoreboard/tools/gain_e11.py", "release": RELEASE, "cfg": cfg,
               "runs": {k: {x: v[x] for x in ("dir", "rows_sha256", "tree", "id")} for k, v in runs.items()},
               "record": rec, "line_gain": {"verdict": res["verdict"], "rule": res["rule"], "vs": cfg["bar_name"]},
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
