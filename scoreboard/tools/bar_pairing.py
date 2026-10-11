#!/usr/bin/env python3
"""Pair a candidate with a champion bar that is the mean of several A/A runs (pcb-wfb, evaluator e5).

The released eval.compare.decide groups rows by board and averages them, so a champion summary that holds the rows
of all its A/A runs IS the published bar, with no change in eval/. This tool builds that summary and applies the
re-run rule of program.md's Gain rules ("the Referee may re-run the boards that changed once, decided before it
sees their new scores"). It routes nothing and scores nothing.

Subcommands (each prints one JSON line; a failed check stops before anything is written):
  prereg   copy the PAIRING and RE-RUN RULE texts of a bead into a report draft, before a candidate row is read
  merge    put the rows of several run summaries of one suite into runs/eval/<out id>/<suite>/summary.json
  publish  publish one stored run summary with the release eval.baselines.publish (rows only, no decision)
  changed  list the boards the re-run rule calls changed (candidate first run against the bar file)

publish and changed refuse to run until the draft holds both rule texts.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import subprocess
import sys
from pathlib import Path

MAIN = Path(__file__).resolve().parents[2]
SAME = ("evaluator", "suite", "suite_sha256", "budget", "hardware", "kicad_version")  # = eval.compare._SAME
T2_FLOOR = 0.03       # re-run rule (a): more than max(.03, 3 x the board's champion spread)
SPREAD_FACTOR = 3.0
EPS = 1e-9            # float guard only: a difference of exactly the threshold is not "more than"
BORDER = 2e-6         # the bar file rounds T2 and spread to 6 decimals; nearer than this is listed as borderline
PAIRING_START = "PAIRING, fixed here"
RERUN_START = "RE-RUN RULE, fixed here"
RULES_END = "Step 2 (this referee step"
RULE_START, RULE_END, RERUN_BULLET = "RULE, fixed here", "REPORT (", "- Re-run set, fixed now"  # one-block layout
H_PAIRING, H_RERUN = "## Pairing (sha256 ", "## Re-run rule (sha256 "
MARK_A, MARK_B = "<!-- changed-boards:start -->", "<!-- changed-boards:end -->"


def stop(msg):
    raise SystemExit(f"bar_pairing: {msg}")


def sha_text(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def sha(p) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
    return json.loads(Path(p).read_text())


def mp(p) -> Path:
    p = Path(p)
    return p if p.is_absolute() else MAIN / p


def rel(p) -> str:
    p = Path(p).resolve()
    return str(p.relative_to(MAIN)) if p.is_relative_to(MAIN) else str(p)


def release_eval(eval_root, release_commit):
    """eval.compare and eval.baselines.publish imported from a checkout of the release commit with a clean eval/."""
    root = mp(eval_root).resolve()

    def g(*args):
        r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
        if r.returncode != 0:
            stop(f"git {' '.join(args)} failed in {rel(root)}: {r.stderr.strip()[:200]}")
        return r.stdout.strip()

    if g("rev-parse", "--show-toplevel") != str(root):
        stop(f"{rel(root)} is not the top of a git checkout")
    head = g("rev-parse", "HEAD")
    if head != release_commit:
        stop(f"{rel(root)} is at {head[:7]}, not at the release commit {release_commit[:7]}")
    dirty = g("status", "--porcelain", "--", "eval")
    if dirty:
        stop(f"eval/ in {rel(root)} differs from the release: {dirty[:200]}")
    sys.path.insert(0, str(root))
    compare = importlib.import_module("eval.compare")
    publish = importlib.import_module("eval.baselines.publish")
    for m in (compare, publish):
        if not Path(m.__file__).resolve().is_relative_to(root):
            stop(f"{m.__name__} was imported from {m.__file__}, not from {rel(root)}")
    if tuple(compare._SAME) != SAME:
        stop(f"eval.compare._SAME is {compare._SAME}, this tool checks {SAME}")
    return root, compare, publish


# ---------------------------------------------------------------- prereg

def rule_texts(description: str) -> tuple[str, str]:
    """The PAIRING and RE-RUN RULE sections of a bead description, unchanged."""
    lines = description.splitlines()

    def idx(prefix):
        hits = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
        if len(hits) != 1:
            stop(f"expected one line starting with {prefix!r} in the bead description, found {len(hits)}")
        return hits[0]

    if not any(ln.startswith(PAIRING_START) for ln in lines) and any(ln.startswith(RULE_START) for ln in lines):
        # one-block layout (pcb-fq8p): "RULE, fixed here ..." up to the "REPORT (" line is the pairing text, whole;
        # its bullet "- Re-run set, fixed now" (with its indented continuation lines) is the re-run text.
        a, c, b = idx(RULE_START), idx(RULE_END), idx(RERUN_BULLET)
        if not a < b < c:
            stop("the rule block of the bead description is out of order")
        e = b + 1
        while e < c and lines[e].startswith(" ") and lines[e].strip():
            e += 1
        return "\n".join(lines[a:c]).strip("\n"), "\n".join(lines[b:e])
    a, b, c = idx(PAIRING_START), idx(RERUN_START), idx(RULES_END)
    if not a < b < c:
        stop("the rule sections of the bead description are out of order")
    return "\n".join(lines[a:b]).strip("\n"), "\n".join(lines[b:c]).strip("\n")


def draft_text(bead: dict, pairing: str, rerun: str, title: str) -> str:
    return "\n".join([
        f"# DRAFT: {title}", "",
        "Status: draft, NO verdict. Nothing in this file is a result until the report of the verdict step exists.",
        f"The two rule texts below are copied unchanged from the description of bead {bead.get('id')} (updated "
        f"{bead.get('updated_at')}) by scoreboard/tools/bar_pairing.py prereg, before any row of the candidate was "
        "read. They are not changed afterwards (the tool refuses to rewrite them).", "",
        f"{H_PAIRING}{sha_text(pairing)[:12]})", "", "```text", pairing, "```", "",
        f"{H_RERUN}{sha_text(rerun)[:12]})", "", "```text", rerun, "```", ""])


def holds_rules(text: str, pairing: str, rerun: str) -> bool:
    return f"```text\n{pairing}\n```" in text and f"```text\n{rerun}\n```" in text


def need_draft(draft) -> Path:
    p = mp(draft)
    t = p.read_text() if p.exists() else ""
    if H_PAIRING not in t or H_RERUN not in t:
        stop(f"{rel(p)} does not hold the pairing and re-run rule texts: run prereg before a candidate row is read")
    return p


def cmd_prereg(a):
    d = load(mp(a.bead_json))
    bead = d[0] if isinstance(d, list) else d
    pairing, rerun = rule_texts(bead["description"])
    out = mp(a.out)
    res = {"bead": bead.get("id"), "out": rel(out), "pairing_sha256": sha_text(pairing)[:12],
           "rerun_sha256": sha_text(rerun)[:12], "pairing_lines": pairing.count("\n") + 1,
           "rerun_lines": rerun.count("\n") + 1}
    if out.exists():
        if not holds_rules(out.read_text(), pairing, rerun):
            stop(f"{rel(out)} exists and its rule texts differ from the bead's: the rule is not changed after it "
                 f"was written")
        print(json.dumps(res | {"action": "unchanged"}))
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(draft_text(bead, pairing, rerun, a.title))
    print(json.dumps(res | {"action": "written"}))
    return 0


# ---------------------------------------------------------------- merge

def merge_runs(paths, expected_sha=None, per_board=None):
    """One summary whose rows are the rows of the given run summaries, one run after another, and whose meta is the
    first run's meta plus merged_from. Later runs may hold a subset of the first run's boards (a re-run)."""
    docs, merged_from, rows = [], [], []
    for i, p in enumerate(paths):
        p = mp(p)
        h = sha(p)
        if expected_sha is not None and h != expected_sha[i]:
            stop(f"{rel(p)} has sha256 {h[:12]}, expected {expected_sha[i][:12]}")
        d = load(p)
        keys = [(r["board"], r.get("seed")) for r in d["rows"]]
        if len(keys) != len(set(keys)):
            stop(f"{rel(p)} holds a board and seed twice")
        docs.append(d)
        merged_from.append({"run": rel(p), "sha256": h, "candidate": d["meta"].get("candidate"),
                            "rows": len(d["rows"])})
        rows += d["rows"]
    m0 = docs[0]["meta"]
    for d, mf in zip(docs[1:], merged_from[1:]):
        diff = [f for f in SAME if d["meta"].get(f) != m0.get(f)]
        if diff:
            stop(f"{mf['run']} differs from {merged_from[0]['run']} in {diff}")
    count: dict[str, int] = {}
    for r in rows:
        count[r["board"]] = count.get(r["board"], 0) + 1
    extra = sorted(set(count) - {r["board"] for r in docs[0]["rows"]})
    if extra:
        stop(f"{len(extra)} boards are not in the first run, e.g. {extra[:3]}")
    if per_board is not None:
        bad = sorted(b for b, n in count.items() if n != per_board)
        if bad:
            stop(f"{len(bad)} boards do not have {per_board} rows, e.g. {bad[:3]}")
    if len(rows) != sum(mf["rows"] for mf in merged_from):
        stop("row count differs from the sum of the runs")
    return {"meta": dict(m0) | {"merged_from": merged_from}, "rows": rows}, count


def bar_mismatches(rows, bar: dict, compare) -> list[str]:
    """Boards where the merged rows, averaged by the evaluator's board rule, differ from the published bar file."""
    by = compare.group_rows(rows)
    n = bar["n_runs"]
    bad = []
    if set(by) != {b["board"] for b in bar["boards"]}:
        return ["board sets differ"]
    for b in bar["boards"]:
        v = compare.board_value(by[b["board"]])
        if (abs((v["T2"] or 0.0) - b["T2"]) > 1e-5 or round(v["clean"] * n) != b["clean_runs"]
                or v["T0"] != b["T0_ok"] or len(by[b["board"]]) != n):
            bad.append(b["board"])
    return bad


def cmd_merge(a):
    champs = load(MAIN / "scoreboard/champions.json")
    _, compare, _ = release_eval(a.eval_root, champs["release_commit"])
    if a.suite_version:
        cs = champs["suites"][a.suite_version]
        paths, want = cs["champion_runs"], cs["champion_runs_sha256"]
        per_board = len(paths)
    else:
        paths, want, per_board = a.runs, None, None
    doc, count = merge_runs(paths, want, per_board)
    doc["aggregate"] = compare.aggregate(doc["rows"])
    res = {"runs": len(paths), "rows": len(doc["rows"]), "boards": len(count),
           "sha256_checked": want is not None, "mean_T2": round(doc["aggregate"]["mean_T2"], 6)}
    if a.bar:
        bad = bar_mismatches(doc["rows"], load(mp(a.bar)), compare)
        if bad:
            stop(f"merged rows differ from the bar file {a.bar} on {len(bad)} boards, e.g. {bad[:3]}")
        res["equals_bar_file"] = a.bar
    out = MAIN / "runs/eval" / a.out_id / doc["meta"]["suite"] / "summary.json"
    text = json.dumps(doc, indent=1)
    if out.exists():
        if out.read_text() != text:
            stop(f"{rel(out)} exists and differs: move it aside first")
        res["action"] = "unchanged"
    else:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text)
        res["action"] = "written"
    print(json.dumps(res | {"out": rel(out), "sha256": sha(out)}))
    return 0


# ---------------------------------------------------------------- publish

def cmd_publish(a):
    need_draft(a.draft)
    champs = load(MAIN / "scoreboard/champions.json")
    root, compare, publish = release_eval(a.eval_root, champs["release_commit"])
    run = mp(a.run)
    d = load(run)
    m = d["meta"]
    problems = []
    if m.get("eval_commit") != champs["release_commit"]:
        problems.append(f"run eval_commit {str(m.get('eval_commit'))[:7]} is not the release commit")
    g = m.get("canary_gate")
    if not isinstance(g, dict) or g.get("flagged") != g.get("total") or g.get("false_positives"):
        problems.append(f"canary gate not passed: {g}")
    if compare.aggregate(d["rows"]) != d["aggregate"]:
        problems.append("stored aggregate differs from eval.compare.aggregate of the rows")
    st = publish.status(m, root)
    if st != m.get("evaluator"):
        problems.append(f"status would be '{st}'")
    out_dir = MAIN / "scoreboard/baselines"
    target = out_dir / f"{m['candidate']}-{m['suite_version']}.json"
    if target.exists() and load(target).get("summary_sha256") != sha(run):
        problems.append(f"{rel(target)} exists and was published from another summary")
    if problems:
        stop("; ".join(problems))
    out = publish.publish(run, out_dir=out_dir, root=root)
    r = load(out)
    agg = r["aggregate"]
    print(json.dumps({"published": rel(out), "status": r["status"], "summary_sha256": r["summary_sha256"][:12],
                      "n": agg["n"], "mean_T2": round(agg["mean_T2"], 6), "T0_failures": agg["T0_failures"],
                      "total_T1": agg["total_T1"], "clean_pass_rate": round(agg["clean_pass_rate"], 6)}))
    return 0


# ---------------------------------------------------------------- changed

def reasons(bar_board: dict, v: dict, n_runs: int) -> tuple[list[str], dict]:
    """Which of the re-run rule's (a), (b), (c) hold for one board, and the numbers behind them.
    bar_board: the board's row in the bar file; v: eval.compare.board_value of the candidate's first-run row."""
    t2 = v["T2"] or 0.0  # the evaluator's rule: an unmeasured board counts as T2 = 0
    thr = max(T2_FLOOR, SPREAD_FACTOR * bar_board["T2_spread"])
    delta = t2 - bar_board["T2"]
    clean = v["clean"] == 1.0
    why = []
    if abs(delta) > thr + EPS:
        why.append("a")
    if (clean and bar_board["clean_runs"] == 0) or (not clean and bar_board["clean_runs"] == n_runs):
        why.append("b")
    if not v["T0"] or (v["T1"] is not None and v["T1"] > 0):
        why.append("c")
    return why, {"bar_T2": bar_board["T2"], "bar_spread": bar_board["T2_spread"], "threshold": round(thr, 6),
                 "cand_T2": round(t2, 6), "delta": round(delta, 6), "bar_clean_runs": bar_board["clean_runs"],
                 "cand_clean": clean, "cand_T0": bool(v["T0"]), "cand_T1": v["T1"],
                 "borderline": abs(abs(delta) - thr) < BORDER}


def changed_for_suite(sv: str, bar: dict, cand: dict, compare) -> tuple[list[dict], dict, list[str]]:
    problems = []
    if cand["meta"].get("suite_sha256") != bar.get("suite_sha256"):
        problems.append(f"{sv}: the candidate run and the bar file have different suite_sha256")
    if cand["meta"].get("suite_version") != sv:
        problems.append(f"{sv}: the candidate run is on {cand['meta'].get('suite_version')}")
    rows = {}
    for r in cand["rows"]:
        if r["board"] in rows:
            problems.append(f"{sv}: {r['board']} has more than one candidate row")
        rows[r["board"]] = r
    bars = {b["board"]: b for b in bar["boards"]}
    if set(rows) != set(bars):
        problems.append(f"{sv}: board sets differ ({len(rows)} candidate, {len(bars)} bar)")
        return [], {}, problems
    if compare.aggregate(cand["rows"]) != cand["aggregate"]:
        problems.append(f"{sv}: stored aggregate differs from eval.compare.aggregate of the rows")
    out, info = [], {"boards": len(rows), "mixed_clean_bar_boards": 0, "not_ok_rows": [], "borderline": [],
                     "T1_unmeasured": []}
    for name in sorted(rows):
        r, b = rows[name], bars[name]
        if r.get("input_sha256") != b.get("input_sha256"):
            problems.append(f"{sv}: {name} input_sha256 differs from the bar's")
        t = r["tiers"]
        v = compare.board_value([t])
        why, nums = reasons(b, v, bar["n_runs"])
        if 0 < b["clean_runs"] < bar["n_runs"]:
            info["mixed_clean_bar_boards"] += 1
        if r.get("status") != "ok" or "censored" in (t.get("flags") or []):
            info["not_ok_rows"].append(name)
        if v["T1"] is None and v["T0"]:
            info["T1_unmeasured"].append(name)
        if nums["borderline"]:
            info["borderline"].append(name)
        if why:
            out.append({"suite": sv, "board": name, "group": b.get("group"), "reason": why} | nums
                       | {"flags": t.get("flags") or [], "runtime_s": r.get("runtime_s")})
    return out, info, problems


def changed_md(changed: list[dict], doc: dict) -> str:
    lines = [MARK_A, "## Changed boards (first run of the candidate against the bar; no verdict)", "",
             f"Written by scoreboard/tools/bar_pairing.py changed from {', '.join(doc['bar_files'])} and "
             f"{', '.join(c['run'] for c in doc['candidate_runs'])}. Rule constants: more than max({T2_FLOOR}, "
             f"{SPREAD_FACTOR:g} x spread); (b) only against 0 of {doc['n_runs']} or {doc['n_runs']} of "
             f"{doc['n_runs']} clean champion runs; (c) T0 or T1 failure.",
             f"Changed: {doc['counts']['changed']} of {doc['counts']['boards']} boards "
             f"({json.dumps(doc['counts']['by_suite'])}; by reason {json.dumps(doc['counts']['by_reason'])}). "
             f"Worst case of the one re-run: {doc['counts']['changed']} x {doc['budget_s']} s = "
             f"{doc['worst_case_s']} s.", "",
             "| suite | board | group | bar T2 | spread | threshold | first-run T2 | delta | champion clean runs | "
             "first run clean | T0 ok | T1 | reason |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in changed:
        lines.append(f"| {c['suite']} | {c['board']} | {c['group']} | {c['bar_T2']:.4f} | {c['bar_spread']:.4f} | "
                     f"{c['threshold']:.4f} | {c['cand_T2']:.4f} | {c['delta']:+.4f} | {c['bar_clean_runs']} | "
                     f"{'yes' if c['cand_clean'] else 'no'} | {'yes' if c['cand_T0'] else 'NO'} | {c['cand_T1']} | "
                     f"{', '.join(c['reason'])} |")
    return "\n".join(lines + [MARK_B, ""])


def cmd_changed(a):
    draft = need_draft(a.draft)
    champs = load(MAIN / "scoreboard/champions.json")
    _, compare, _ = release_eval(a.eval_root, champs["release_commit"])
    changed, problems, infos, n_runs = [], [], {}, set()
    doc = {"task": a.task, "generated_by": "scoreboard/tools/bar_pairing.py changed",
           "rule": {"draft": rel(draft), "a": f"|first-run T2 - bar T2| > max({T2_FLOOR}, {SPREAD_FACTOR:g} x spread)",
                    "b": "clean where the champion was clean in 0 runs, or not clean where it was clean in all runs",
                    "c": "T0 failure (eval.compare.board_value) or T1 shorts > 0"},
           "release_commit": champs["release_commit"], "budget_s": a.budget_s, "bar_files": [],
           "candidate_runs": []}
    for sv, bar_p, run_p in a.item:
        bar, cand = load(mp(bar_p)), load(mp(run_p))
        ch, info, pr = changed_for_suite(sv, bar, cand, compare)
        changed += ch
        problems += pr
        infos[sv] = info
        n_runs.add(bar["n_runs"])
        doc["bar_files"].append(bar_p)
        doc["candidate_runs"].append({"suite": sv, "suite_folder": cand["meta"].get("suite"), "run": run_p,
                                      "sha256": sha(mp(run_p)), "candidate": cand["meta"].get("candidate")})
    if len(n_runs) != 1:
        problems.append(f"bar files have different run counts {sorted(n_runs)}")
    if problems:
        stop("; ".join(problems[:6]))
    by_suite = {sv: sum(c["suite"] == sv for c in changed) for sv, _, _ in a.item}
    by_reason = {k: sum(k in c["reason"] for c in changed) for k in "abc"}
    doc |= {"n_runs": n_runs.pop(), "suites": infos, "changed": changed,
            "rerun_boards": {c["suite_folder"]: [x["board"] for x in changed if x["suite"] == c["suite"]]
                             for c in doc["candidate_runs"]},
            "counts": {"boards": sum(i["boards"] for i in infos.values()), "changed": len(changed),
                       "by_suite": by_suite, "by_reason": by_reason,
                       "by_group": {g: sum(c["group"] == g for c in changed)
                                    for g in sorted({str(c["group"]) for c in changed})}},
            "worst_case_s": len(changed) * a.budget_s}
    out = mp(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(doc, indent=1) + "\n")
    text = draft.read_text()
    section = changed_md(changed, doc)
    if MARK_A in text and MARK_B in text:
        text = text[:text.index(MARK_A)] + section + text[text.index(MARK_B) + len(MARK_B):].lstrip("\n")
    else:
        text = text.rstrip("\n") + "\n\n" + section
    draft.write_text(text)
    print(json.dumps({"changed": len(changed), "boards": doc["counts"]["boards"], "by_suite": by_suite,
                      "by_reason": by_reason, "by_group": doc["counts"]["by_group"],
                      "worst_case_s": doc["worst_case_s"],
                      "not_ok_rows": {sv: i["not_ok_rows"] for sv, i in infos.items()},
                      "borderline": {sv: i["borderline"] for sv, i in infos.items()},
                      "T1_unmeasured": {sv: i["T1_unmeasured"] for sv, i in infos.items()},
                      "out": rel(out), "draft": rel(draft)}))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("prereg")
    p.add_argument("--bead-json", required=True, help="output of `bd show <id> --json`")
    p.add_argument("--out", required=True, help="report draft (markdown)")
    p.add_argument("--title", required=True)
    p.set_defaults(fn=cmd_prereg)
    p = sub.add_parser("merge")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--suite-version", help="champions.json suite key: its champion_runs, sha256-checked")
    g.add_argument("--runs", nargs="+", help="run summaries, the full first run first")
    p.add_argument("--out-id", required=True, help="runs/eval/<out id>/<suite>/summary.json")
    p.add_argument("--bar", help="published bar file the merged rows must reproduce board by board")
    p.add_argument("--eval-root", required=True, help="checkout of the release commit (eval/ imported from it)")
    p.set_defaults(fn=cmd_merge)
    p = sub.add_parser("publish")
    p.add_argument("--run", required=True, help="stored run summary.json")
    p.add_argument("--draft", required=True)
    p.add_argument("--eval-root", required=True)
    p.set_defaults(fn=cmd_publish)
    p = sub.add_parser("changed")
    p.add_argument("--item", nargs=3, action="append", required=True, metavar=("SUITE_VERSION", "BAR", "RUN"))
    p.add_argument("--draft", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--task", default="pcb-wfb")
    p.add_argument("--budget-s", type=int, default=300)
    p.add_argument("--eval-root", required=True)
    p.set_defaults(fn=cmd_changed)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
