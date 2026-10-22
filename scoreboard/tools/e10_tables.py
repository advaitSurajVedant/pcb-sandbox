"""pcb-u6kj: the e10 tables (dev-v2-rs2, place-v2-rs2), one line per scored run; the successor of
scoreboard/tools/e9_tables.py under evaluator e10.

RULES (written 2026-10-21 before any e10 row was tallied; a change is a new tool, never an edit):
  board set, clean, mean T2, censored, errors, cap, layout
              exactly e9_tables.tally (imported, not copied): the rs suite file's boards, one row each; clean =
              tiers.clean_pass (place: and P0_ok); per size band from the suite file's band (small <= 120 pads,
              medium 121-250, large > 250); mean T2 = the evaluator's own rule (None as 0 over all counted boards),
              with the mean over the uncensored boards beside it; censored = status "timeout", listed, never clean.
  identity    every run's tree (a dev run's meta eval_commit, a place run's job commit given with ::TREE_REV) holds
              e10's content under the e10 guard (scoreboard/tools/e10_tree_rule.py: verdict "content" == "e10",
              no file missing, extra or different, eval/RELEASES left out), AND the guard reads ok on the main
              tree's working files (so eval/RELEASES there holds e10's record line). Why not "ok on the run tree":
              e10's first job ran from the owner's commit 6be720d5 itself, whose eval/RELEASES predates the record
              line (the job never reads RELEASES; e10_v34/make_plan.py gate). A dev run's meta evaluator is e10 and
              its suite is the suite. The rows file's sha256 is recorded before anything is tallied. (This rule
              was settled before the first tally: the first call stopped at identity, no row was read.)
  T0, T1      added beside the e9 table: T0 fails = rows whose tiers.T0_integrity_ok is not True; T1 boards = rows
              whose tiers.T1_shorts is above 0 (None counts as unmeasured, listed).
  lost vs e9  only with --e9 E9_RUN_DIR[,E9_RUN_DIR...] (runs scored under e9 on the e9 rs suite of the same
              boards): the boards clean in EVERY given e9 run and not clean in an e10 run, one line each with the
              e10 row's facts only (status, T0, T1, T2, opens = required_joins all - made, counted errors and their
              types, runtime). No cause is assigned by this tool: widths and time are named by the reader from
              those facts. The e9 runs' rows are read as stored (their sha256 recorded), not re-guarded here
              (their own e9 table names their guard).

Usage: e10_tables.py SUITE OUT_STEM [--e9 DIR[,DIR...]] RUN_DIR[::TREE_REV] ...
       writes OUT_STEM.json and OUT_STEM.md; prints one JSON line (ok, problems, per-run clean totals only).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from e9_tables import LAYOUT, censored, fmt, is_clean, manifest, read_run, tally  # noqa: E402,F401

RELEASE = "e10"
GUARD = "scoreboard/tools/e10_tree_rule.py"


def check_identity(kind: str, meta: dict, suite: str, tree: str | None) -> tuple[str | None, list[str]]:
    probs = []
    if kind == "dev":
        tree = tree or meta.get("eval_commit")
        if meta.get("evaluator") != RELEASE or meta.get("suite") != suite:
            probs.append(f"meta evaluator {meta.get('evaluator')} suite {meta.get('suite')}")
    if not tree:
        return None, probs + ["no tree to check (a place run needs ::TREE_REV)"]
    import e10_tree_rule

    v = e10_tree_rule.read(ROOT, tree)
    if v.get("content") != RELEASE or v.get("n_missing") or v.get("n_extra") or v.get("n_wrong"):
        probs.append(f"tree {tree} does not hold e10's content")
    if not e10_tree_rule.read(ROOT, None).get("ok") and not e10_tree_rule.only_e11_stage(ROOT) \
            and not _e11_live():
        probs.append("main tree's working files fail the e10 guard (no e10 record line?)")
    return tree, probs


def _e11_live() -> bool:
    """Amendment of 2026-10-22 00:25 (pcb-zbd6 step 1 prep; written while v37's e10 r3 ran, before any r3 row was
    read). The owner's bump to e11 (88a24b80) and its record line make the main tree e11's, so the clause above (main
    tree = e10's content + e10's record line) can no longer hold. It is met as well when the main tree passes e11's own
    guard (scoreboard/tools/e11_tree_rule.py, content pinned by sha256) AND eval/RELEASES there still holds e10's
    record line. e11 changes no tier (stored e10 rows re-scored under e11: 91 of 91 identical, pcb-nc4l) and no table
    code; each run's own tree must still hold e10's content (the check above), so this never makes an e11 run an e10
    one."""
    import e10_tree_rule
    import e11_tree_rule

    return bool(e11_tree_rule.read(ROOT, None).get("ok")) and \
        bool(e10_tree_rule.read(ROOT, None).get("releases_has_e10_line"))


def t0_t1(rows: list[dict]) -> dict:
    t = [(r["board"], r.get("tiers") or {}) for r in rows]
    return {"T0_fails": sorted(b for b, x in t if x.get("T0_integrity_ok") is not True),
            "T1_boards": sorted(b for b, x in t if (x.get("T1_shorts") or 0) > 0),
            "T1_unmeasured": sorted(b for b, x in t if x.get("T1_shorts") is None)}


def facts(r: dict) -> dict:
    t = r.get("tiers") or {}
    d = t.get("detail") or {}
    j = d.get("required_joins") or {}
    opens = (j["all"] - j["made"]) if isinstance(j.get("all"), int) and isinstance(j.get("made"), int) else None
    return {"board": r["board"], "status": r.get("status"), "T0": t.get("T0_integrity_ok"), "T1": t.get("T1_shorts"),
            "T2": t.get("T2_legal_completion"), "opens": opens, "T3": t.get("T3_drc_errors"),
            "counted_types": d.get("counted_types") or {}, "runtime_s": t.get("T5_runtime_s")}


def lost_vs_e9(kind: str, rows: list[dict], e9_runs: list[tuple[str, list[dict], str]]) -> dict:
    sets = [{r["board"] for r in rs if is_clean(kind, r)} for _, rs, _ in e9_runs]
    every = set.intersection(*sets) if sets else set()
    now = {r["board"] for r in rows if is_clean(kind, r)}
    by = {r["board"]: r for r in rows}
    return {"e9_runs": [{"dir": d, "rows_sha256": s} for d, _, s in e9_runs], "e9_clean_every_run": len(every),
            "lost": [facts(by[b]) for b in sorted(every - now) if b in by],
            "gained": sorted(now - every)}


def line(f: dict) -> str:
    ty = ", ".join(f"{k} {v}" for k, v in sorted(f["counted_types"].items())) or "none"
    return (f"- {f['board']}: status {f['status']}, T0 {f['T0']}, T1 {f['T1']}, T2 {fmt(f['T2'])}, opens {f['opens']}, "
            f"counted errors {f['T3']} ({ty}), runtime {fmt(f['runtime_s'], 1)} s")


def markdown(suite: str, runs: list[dict], man: dict) -> str:
    nb = man["bands"]
    head = (f"# e10 table, {suite} (clean boards per size band; small/medium/large = {nb['small']}/{nb['medium']}/"
            f"{nb['large']} boards)\n\n| run | clean small | clean medium | clean large | clean | T0 fails | T1 boards "
            f"| mean T2 | mean T2 uncensored | counted errors | T3_all | censored | T2 none | cap |\n|" + "---|" * 14 + "\n")
    out = []
    for r in runs:
        t, b, x = r["table"], r["table"]["bands"], r["t0_t1"]
        out.append(f"| {r['run']} | {b['small']['clean']} | {b['medium']['clean']} | {b['large']['clean']} | "
                   f"{t['clean']} of {t['n']} | {len(x['T0_fails'])} | {len(x['T1_boards'])} | {fmt(t['mean_T2'])} | "
                   f"{fmt(t['mean_T2_uncensored'])} | {t['counted_errors']} | {t['T3_all']} | {len(t['censored'])} | "
                   f"{len(t['T2_none'])} | {len(t['cap_flagged'])} |")
    out += ["", "Mean T2 per band: " + "; ".join(
        f"{r['run']} " + ", ".join(f"{k} {fmt(v['mean_T2'])}" for k, v in r["table"]["bands"].items()) for r in runs)]
    for r in runs:
        lv = r.get("lost_vs_e9")
        if lv is None:
            continue
        out += ["", f"{r['run']}: boards clean in all {len(lv['e9_runs'])} e9 runs ({lv['e9_clean_every_run']}) "
                f"but not clean here: {len(lv['lost'])}", ""] + [line(f) for f in lv["lost"]]
        out += ["", f"Clean here, not clean in every e9 run: {len(lv['gained'])}: {', '.join(lv['gained']) or 'none'}"]
    out += ["", "Layout numbers on the clean boards (means; beside the clean count, never a tier):", "",
            "| run | n | " + " | ".join(LAYOUT) + " |", "|---|---|" + "---|" * len(LAYOUT)]
    for r in runs:
        lc = r["table"]["layout_clean"]
        out.append(f"| {r['run']} | {lc['n']} | " + " | ".join(fmt(lc[k]) for k in LAYOUT) + " |")
    out += ["", "Rules: scoreboard/tools/e10_tables.py docstring. Rows sha256 and trees: the .json beside this file."]
    return head + "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    e9dirs: list[str] = []
    if "--e9" in argv:
        i = argv.index("--e9")
        e9dirs = [x for x in argv[i + 1].split(",") if x]
        argv = argv[:i] + argv[i + 2:]
    if len(argv) < 3:
        print((__doc__ or "").split("Usage:")[-1].strip())
        return 2
    suite, stem, specs = argv[0], Path(argv[1]), argv[2:]
    man = manifest(suite)
    e9_runs = []
    for d in e9dirs:
        _, rs, _, sha = read_run((ROOT / d) if not Path(d).is_absolute() else Path(d))
        e9_runs.append((d, rs, sha))
    runs, problems = [], []
    for spec in specs:
        d, _, tree = spec.partition("::")  # run ids hold "@", so the tree rides after "::"
        run_dir = (ROOT / d) if not Path(d).is_absolute() else Path(d)
        kind, rows, meta, sha = read_run(run_dir)
        tree, probs = check_identity(kind, meta, suite, tree or None)
        skipped = []
        if kind == "place":
            s = run_dir / "summary.json"
            skipped = json.loads(s.read_text()).get("skipped_no_free_part", []) if s.is_file() else []
        t = tally(kind, rows, man, skipped) if not probs else {}
        probs += t.get("problems", [])
        problems += [f"{d}: {p}" for p in probs]
        run = {"run": run_dir.parent.name, "dir": d, "kind": kind, "rows_sha256": sha, "tree": tree, "guard": GUARD,
               "table": t, "t0_t1": t0_t1(rows) if not probs else {}}
        if e9_runs and not probs:
            run["lost_vs_e9"] = lost_vs_e9(kind, rows, e9_runs)
        runs.append(run)
    res = {"ok": not problems, "problems": problems, "clean": {r["run"]: r["table"].get("clean") for r in runs}}
    if not problems:
        stem.parent.mkdir(parents=True, exist_ok=True)
        stem.with_suffix(".json").write_text(json.dumps({"suite": suite, "tool": "scoreboard/tools/e10_tables.py",
                                                         "release": RELEASE, "runs": runs}, indent=1))
        stem.with_suffix(".md").write_text(markdown(suite, runs, man))
    print(json.dumps(res))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
