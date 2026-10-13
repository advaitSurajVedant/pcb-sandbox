#!/usr/bin/env python3
"""Section 6 under comparison release g1 on a placement suite, from stored rows, with the sides as arguments (pcb-r7bm).

The place-v1 section-6 tool (decide_place_v1_e7.py) computes e7's comparison by its own text and is closed. This tool
reads the same five conditions with g1's decide(): the bytes of eval/compare.py at commit 4507179, taken from git,
checked by blob id and loaded by path, so the reading does not depend on the tree the tool runs in. Two modes:
- CONTROL (F6): A = B = the champion's runs named in the suite's bar file. It must show conditions 2, 4 and 5
  holding, condition 3 failing with every difference 0, and the word inconclusive (condition 1 holds) or reject
  through condition 1 alone. It reads no candidate row. Its files are written whatever it shows; exit 3 = it does
  not show that, and no candidate reading may follow.
- CANDIDATE: A = the runs the cfg names, B = the bar file's runs. On a suite read with the role dev the cfg must name
  a control of the same suite, bar and tool that passed.

The arguments are one JSON file (--cfg). The rules step writes the report's head (the RULES section, made from the cfg
alone) and records the sha256 of the head, of the cfg and of this file; it opens no row. The run step stops unless all
three are the recorded ones. Reads stored rows and published files only: routes nothing, runs no placer, calls no
hidden test, and writes only <stem>.md, <stem>.json and the rules file (never champions.json, evaluated.txt, a noise
file or a bar). A word of promote is a reading; a promotion is a later step on a PLAN's order.

usage: uv run python scoreboard/tools/decide_place_suite_g1.py rules --cfg FILE [--root DIR] [--out DIR]
       uv run python scoreboard/tools/decide_place_suite_g1.py run --cfg FILE [--root DIR] [--out DIR] [--check]
--root DIR: a made-up tree (every input and output under DIR). --out DIR: read the real tree, write under DIR.
exit 2 = a stop condition (nothing written); exit 1 = --check found a stored reading that differs; exit 3 = a control
that does not show what it must.

cfg keys: task, date, mode (control | candidate), suite, role (dev | guard), bar, pin, stem, rules_file, knew (list
of sentences: what I knew of the rows when the rules were fixed); optional champion (default "grid packing"),
suite_sha256, control (the stem of a control's report; needed for a candidate on a role-dev suite); for a candidate:
candidate {id, version, commit, source, runs, counts_by (run_reports | composed_record), run_reports (for
run_reports), partial_runs (optional: runs that may hold a part of the suite's boards; never the first run)}.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/decide_place_suite_g1.py"
G1 = {"release": "g1", "commit": "4507179", "path": "eval/compare.py",
      "blob": "c6d013aa1b2e756aef860695929d7569eddcc813", "gate": "g1"}
NAME = "_g1_compare_at_4507179"  # the loaded module's own name: never "eval.compare"
MODES, ROLES, COUNTS_BY = ("control", "candidate"), ("dev", "guard"), ("run_reports", "composed_record")
COND = ("1_integrity_and_no_shorts", "2_not_worse", "3_improves", "4_no_regression", "5_same_conditions")
COND1_ALONE = "failed 1_integrity_and_no_shorts"
NOT_WRITTEN = ("scoreboard/champions.json, scoreboard/evaluated.txt, the noise files, the bars and every published "
               "report of e7's readings are not written; no hidden-test call")


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_decide_place_suite_g1",
                                                  Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _tool("gain_place_suite_e7")   # read-only use: runs_of() (a place-v2 run's stop checks), Stop, sha, the marker
D = _tool("decide_place_v1_e7")    # the closed place-v1 tool's pure helpers: void rows (R4), the adapter (R5)
Stop, sha, MARK_LINE, head_of, r6 = S.Stop, S.sha, S.MARK_LINE, S.V.head_of, D.r6


def blob_id(data: bytes) -> str:
    """git's blob id of these bytes."""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def gate_check(mod) -> None:
    if getattr(mod, "GATE", None) != G1["gate"]:
        raise Stop(f"the loaded comparison's GATE reads {getattr(mod, 'GATE', None)!r}, not {G1['gate']!r}")


def g1_load(repo: Path = ROOT, blob: str = G1["blob"]):
    """F1: g1's comparison from git, by blob id, as a module under its own name. Anything else stops."""
    r = subprocess.run(["git", "show", f"{G1['commit']}:{G1['path']}"], cwd=repo, capture_output=True)
    if r.returncode != 0:
        raise Stop(f"git gives no {G1['commit']}:{G1['path']}: {r.stderr.decode(errors='replace').strip()[:120]}")
    if blob_id(r.stdout) != blob:
        raise Stop(f"{G1['commit']}:{G1['path']} has blob id {blob_id(r.stdout)}, the pinned one is {blob}")
    mod = sys.modules.get(NAME)
    if mod is None:
        with tempfile.TemporaryDirectory(prefix="g1-compare-") as d:
            f = Path(d) / "compare.py"
            f.write_bytes(r.stdout)
            spec = importlib.util.spec_from_file_location(NAME, f)
            mod = importlib.util.module_from_spec(spec)
            sys.modules[NAME] = mod
            try:
                spec.loader.exec_module(mod)
            except BaseException:
                sys.modules.pop(NAME, None)
                raise
    gate_check(mod)
    return mod, dict(G1, read_by=ME, loaded_as=NAME)


def cfg_load(path) -> tuple:
    raw = Path(path).read_bytes()
    c = json.loads(raw)
    miss = [k for k in ("task", "date", "mode", "suite", "role", "bar", "pin", "stem", "rules_file", "knew")
            if k not in c]
    cand = c.get("candidate") or {}
    if c.get("mode") == "candidate":
        miss += [f"candidate.{k}" for k in ("id", "version", "commit", "source", "runs", "counts_by") if k not in cand]
        if cand.get("counts_by") == "run_reports" and "run_reports" not in cand:
            miss.append("candidate.run_reports")
    if miss:
        raise Stop(f"cfg: missing {miss}")
    if c["mode"] not in MODES or c["role"] not in ROLES:
        raise Stop(f"cfg: mode is one of {MODES} and role one of {ROLES}")
    if c["mode"] == "control" and (cand or c.get("control")):
        raise Stop("cfg: a control names no candidate and no control (it reads no candidate row)")
    if c["mode"] == "candidate":
        runs, part = cand["runs"], cand.get("partial_runs") or []
        if cand["counts_by"] not in COUNTS_BY or not isinstance(runs, list) or not runs or len(set(runs)) != len(runs):
            raise Stop(f"cfg: candidate.counts_by is one of {COUNTS_BY}; candidate.runs is a list of different run ids")
        if not set(part) <= set(runs[1:]):
            raise Stop("cfg: candidate.partial_runs must be runs of the candidate, never its first run")
        if cand["counts_by"] == "run_reports" and (len(cand["run_reports"]) != len(runs) or part):
            raise Stop("cfg: counts_by run_reports needs one run report a run and no partial run")
        if c["role"] == "dev" and not c.get("control"):
            raise Stop("cfg: a candidate on a suite read with the role dev must name the suite's control (F6)")
    paths = [c["bar"], c["stem"], c["rules_file"], *(cand.get("run_reports") or []), *([c["control"]] if c.get("control") else [])]
    names = [c["suite"], *(cand.get("runs") or [])]
    if any(Path(p).is_absolute() or ".." in Path(p).parts for p in paths) or any("/" in x or ".." in x for x in names):
        raise Stop("cfg: a path that is absolute or holds '..', or a suite or run id that holds '/'")
    if not isinstance(c["knew"], list) or not c["knew"]:
        raise Stop("cfg: knew must be a list of sentences (what was known of the rows when the rules were fixed)")
    return c, sha(raw)


def champion_of(c: dict) -> str:
    return c.get("champion") or "grid packing"


def rules(c: dict) -> list:
    """The RULES of one reading, from the cfg alone (F4: each rule of the place-v1 tool says carried or changed)."""
    cand, ctl, role = c.get("candidate") or {}, c["mode"] == "control", c["role"]
    part = cand.get("partial_runs") or []
    a_side = ("A = B: the champion's rows on both sides (the control, rule C1); no candidate row is read" if ctl else
              f"Candidate A = {cand['id']} ({cand['version']} at {cand['commit']}): every row of its runs "
              f"{', '.join(cand['runs'])} as seeds a board; "
              + (f"a run that may hold a part of the suite's boards: {', '.join(part)}; every other run holds exactly "
                 "the suite's boards" if part else "each run holds exactly the suite's boards"))
    counts = ("no candidate run is read" if ctl else
              "a run of the candidate counts by the stop checks of gain_place_suite_e7.runs_of(), unchanged: a "
              "complete run whose run report says 'complete run for the verdict' with 0 failed checks, rows equal to "
              "the lines published in the run report, no LOADED wave, every wave by the release tree or the tree rule"
              if cand["counts_by"] == "run_reports" else
              "a run of the candidate counts as under the place-v1 tool: its rows file is the composed e7 file "
              "(sha256 in runs/referee/e7-step3/place-composed-record.json)")
    return [
        f"F1 THE COMPARISON is release {G1['release']}'s: the bytes of {G1['path']} at commit {G1['commit']}, read from "
        f"git, their blob id checked against {G1['blob']}, loaded from a file by path under their own module name; the "
        f"module's GATE must read \"{G1['gate']}\". A blob git does not give, another blob id or another GATE stops "
        "the tool. The words and every condition are decide()'s own.",
        f"R1 SIDES: changed, because the place-v1 tool's text names place-v1's run ids and two fixed candidates, and "
        f"the sides are arguments here. Champion B = {champion_of(c)}: every row of the runs named in the bar file "
        f"{c['bar']}, as that many seeds a board; each rows file must be the bar file's by id and sha256. {a_side}. "
        "Carried: decide() takes per-(board, seed) rows and averages a board's seeds before anything else; condition "
        "4 reads 'clean on every seed' for B, and A's clean share below 1 as 'not clean'.",
        "R2 SECOND READING: " + ("changed, because a first-run reading of the control would not be A = B: none is "
                                 "computed." if ctl else
                                 f"carried. Labelled 'first run alone': A = the candidate's first run only "
                                 f"({cand['runs'][0]}), B as in R1. It never replaces R1's word; the report says "
                                 "whether it differs."),
        f"R3 ROLE: changed, because place-v2 exists now and is the suite that decides (the accepted request "
        f"comms/rfc/2026-10-11-second-placement-suite.md part (iii), letter B: place-v2 decides promotion, place-v1 "
        f"guards). The role is the cfg's: {c['suite']} is read with the role \"{role}\", and this reading's word is "
        f"decide() under that role. Beside it the report gives decide() under the other role, labelled as not the "
        "suite's word. Only a suite read with the role dev can read promote; a guard's best word is INCONCLUSIVE "
        "(carried).",
        "R4 P0 FIRST: carried. A void row (P0_ok false) must carry T0 false, T2 = 0, clean false and the flag P0, so "
        "that decide() reads it as a T0 failure with T2 0; a row that breaks this, or the flag P0 on a row whose P0 "
        "passed, stops the tool.",
        "R5 CONDITION 5 through the adapter: carried (place_suite's meta.json has none of decide()'s six names). "
        "evaluator = the rows' evaluator; suite and suite_sha256 = the meta key's suite and manifest_sha256; budget = "
        "the pin (name, commit, eval_commit, budget_s, seed) and placer_cap_s; kicad_version = the versions in the "
        "routed rows' detail; hardware = the number of pinned CPUs and the jobs of the run (the runner stores no "
        "machine name: a gap). Runs of one side that differ among themselves in these fields stop the tool; every row "
        "must say scorer p1 and carry the pin. Added, because the sides are arguments: the evaluator must be e7, the "
        "key's suite the cfg's suite, its manifest sha256 the suite file's and the bar file's, the pin's commit the "
        "cfg's pin.",
        "R6 REGRESSION LIST: carried in substance, changed in its words because the old text names place-v1. Neither "
        "placement suite has an earlier champion (grid packing is the first on both), so no regression list exists: "
        "decide() is called without one and condition 4 reads this suite only.",
        f"R7 WHAT COUNTS: changed, because of release g1 and because place-v2's rows are runs of their own, not "
        f"composed files. The comparison is F1's, so no file of eval/ in the tree the tool runs in enters the "
        f"computation but the suite file eval/suites/{c['suite']}.json, which must have the sha256 the bar file names: "
        f"the place-v1 tool's tree guard and its three amendments have no object here. The champion's runs count by "
        f"the bar file's rows sha256; {counts}. This is a reading, not a promote decision: {NOT_WRITTEN}.",
        "C1 THE CONTROL (F6): decide() for the champion's runs against the same runs. It must show: conditions 2, 4 "
        "and 5 hold; condition 3 does not; every paired difference is 0 and no board is won or lost; the word is "
        f"INCONCLUSIVE when condition 1 holds on the champion's own rows and REJECT with the reason '{COND1_ALONE}' "
        "when it does not (a board that fails P0 counts as a T0 failure). Anything else: the control's report says "
        "so, the tool exits 3, and no candidate row is read. A candidate on a suite read with the role dev is read "
        "only when the cfg names a control of the same suite, bar file (by sha256) and tool (by sha256) that passed.",
        "C2 CONDITION 1 IS READ AS IT IS (F8): the report names every board behind a failed condition 1 with each "
        "row's run, P0, T0 and T1, and gives conditions 2 to 5 with their numbers all the same. No rule is bent: a "
        "reject is the reading.",
        "C3 g1's CONDITION 2: its clean half reads the interval over B's steady boards only. The report lists the "
        "boards left out (clean_left_out: clean in some of B's rows and not in others) and gives the interval over "
        "all boards beside it, labelled as not read by g1.",
    ]


def rules_text(c: dict) -> str:
    cand, ctl = c.get("candidate") or {}, c["mode"] == "control"
    who = "the control (grid packing against its own runs)" if ctl else f"{cand['id']} against {champion_of(c)}"
    L = [f"# {c['suite']} under e7, comparison release g1: section 6 for {who}", "",
         f"Task {c['task']}, {c['date']}. Section 6 of eval/PROTOCOL.md read from stored rows by {ME}: no run, no "
         "promote decision, no hidden-test call. Every number below the marker line is in the .json beside this file.",
         "", "## Rules (written from the cfg alone and hashed, with the cfg and the tool, before any row was read)", ""]
    L += [f"- {r}" for r in rules(c)]
    L += ["", "## What I knew of the rows when the rules were fixed", ""] + [f"- {k}" for k in c["knew"]]
    L += ["", "## The sides as the cfg names them", "", "```json",
          json.dumps({k: c[k] for k in sorted(c) if k != "knew"}, indent=1), "```", "", MARK_LINE]
    return "\n".join(L) + "\n"


def tool_sha() -> str:
    return sha(Path(__file__).read_bytes())


def fix_rules(c: dict, cfg_sha: str, cfg_path: str, out: Path) -> int:
    """Write the head and record the three hashes, once. Opens no row."""
    p, md = out / c["rules_file"], out / (c["stem"] + ".md")
    for q in (p, md, out / (c["stem"] + ".json")):
        if q.exists():
            raise Stop(f"{q.name} exists: the rules are fixed once")
    head = rules_text(c)
    if head_of(head) != head:
        raise Stop("the generated head does not end at its marker line")
    for q in (p, md):
        q.parent.mkdir(parents=True, exist_ok=True)
    md.write_text(head)
    rec = {"task": c["task"], "tool": ME, "tool_sha256": tool_sha(), "cfg": str(cfg_path), "cfg_sha256": cfg_sha,
           "file": c["stem"] + ".md", "what": "the head of the .md up to and including the marker line",
           "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "sha256": sha(head.encode())}
    p.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(dict(rec, rules=len(rules(c)), rows_opened=0)))
    return 0


def rules_fixed(c: dict, cfg_sha: str, head: str, out: Path, tool: str | None = None) -> dict:
    p = out / c["rules_file"]
    if not p.exists():
        raise Stop(f"{c['rules_file']} is missing: run the rules step before any row is read")
    rec = json.loads(p.read_text())
    if rec.get("cfg_sha256") != cfg_sha:
        raise Stop("the cfg file is not the one whose sha256 was recorded with the rules")
    if rec.get("sha256") != sha(head.encode()) or head != rules_text(c):
        raise Stop("the report's head is not the text whose sha256 was recorded")
    if rec.get("tool_sha256") != (tool or tool_sha()):
        raise Stop("this tool is not the file whose sha256 was recorded with the rules")
    return {"file": c["rules_file"], "time": rec["time"], "sha256": rec["sha256"], "cfg_sha256": cfg_sha,
            "tool_sha256": rec["tool_sha256"]}


def load_run(run: str, suite: str, ids: list, partial: bool, root: Path):
    """One run's stored rows in file order, its meta and the rows file's sha256, after the board-set stop checks."""
    d = root / "runs/eval" / run / suite
    if not (d / "rows.jsonl").exists() or not (d / "meta.json").exists():
        raise Stop(f"{run}: no rows file or no meta file for {suite}")
    raw = (d / "rows.jsonl").read_bytes()
    rows = [json.loads(x) for x in raw.decode().splitlines() if x.strip()]
    got = [r.get("board") for r in rows]
    if len(set(got)) != len(got) or not got or not set(got) <= set(ids) or (not partial and set(got) != set(ids)):
        raise Stop(f"{run}: {len(got)} rows are not the suite's {len(ids)} boards, each once")
    return rows, json.loads((d / "meta.json").read_text()), sha(raw)


def side_rows(name: str, runs: list, c: dict, ssha: str, ids: list, partial: list, root: Path):
    """A side's runs after rules R4 and R5: ({run: (rows, meta, sha256)}, the side's condition-5 fields)."""
    loaded, fields, problems = {}, [], []
    for run in runs:
        rows, meta, s = load_run(run, c["suite"], ids, run in partial, root)
        problems += D.void_problems(run, rows)
        f = D.run_fields(rows, meta, problems, run)
        if (f["evaluator"], f["suite"], f["suite_sha256"], (f["budget"]["inner_router"] or {}).get("commit")) != (
                "e7", c["suite"], ssha, c["pin"]):
            problems.append(f"{run}: evaluator, suite, suite sha256 or inner router is not the cfg's")
        loaded[run] = (rows, meta, s)
        fields.append(f)
    meta = D.side_meta(name, fields, problems)
    if problems:
        raise Stop("; ".join(problems[:4]))
    return loaded, meta


def reading(cmp, a_rows: list, b_rows: list, meta_a: dict, meta_b: dict, role: str) -> dict:
    """g1's decide() under the suite's role and under the other one, with each condition's numbers. Pure."""
    by = {x: cmp.decide(a_rows, b_rows, meta_a, meta_b, x) for x in ROLES}
    own, dev = by[role], by["dev"]
    va = {k: cmp.board_value(v) for k, v in cmp.group_rows(a_rows).items()}
    vb = {k: cmp.board_value(v) for k, v in cmp.group_rows(b_rows).items()}
    boot = {k: {x: (r6(y) if x != "n" else y) for x, y in v.items()} for k, v in dev["bootstrap"].items()}
    agg = lambda rows: {k: r6(v) if isinstance(v, float) else v for k, v in cmp.aggregate(rows).items()}  # noqa: E731
    always = sorted(k for k in vb if vb[k]["clean"] == 1.0)
    return {
        "role": role, "word": own["decision"].upper(), "reason": own["reason"],
        "words_by_role": {x: {"word": by[x]["decision"].upper(), "reason": by[x]["reason"]} for x in ROLES},
        "conditions": dev["conditions"], "clean_left_out": dev["clean_left_out"], "gate": dev["params"]["GATE"],
        "numbers": {
            "1": {"A_boards_with_T0_false_or_T1_not_0": sorted(k for k in va if not (va[k]["T0"] and va[k]["T1"] == 0))},
            "2": {"T2_lower_bound": boot["T2"]["lo"], "clean_steady_lower_bound": boot["clean_pass_steady"]["lo"],
                  "clean_steady_boards": boot["clean_pass_steady"]["n"], "clean_left_out": dev["clean_left_out"],
                  "clean_all_boards_lower_bound_not_read_by_g1": boot["clean_pass"]["lo"],
                  "needs_at_least": -cmp.GATE_EPS},
            "3": {"T2": boot["T2"], "clean_pass": boot["clean_pass"], "clean_pass_steady": boot["clean_pass_steady"],
                  "T3": boot["T3"], "dominates_t0_t3": dev["dominates_t0_t3"], "wins": dev["wins"],
                  "losses": dev["losses"], "ties": dev["ties"], "per_tier": dev["per_tier"]},
            "4": {"B_clean_on_every_seed": always,
                  "rows_of_A_on_them": {k: va[k]["seeds"] for k in always if k in va},
                  "of_them_not_clean_for_A": dev["regressed_boards"]},
            "5": {"mismatch": dev["mismatch"]},
        },
        "seeds_of_A_per_board": sorted({v["seeds"] for v in va.values()}),
        "seeds_of_B_per_board": sorted({v["seeds"] for v in vb.values()}),
        "aggregate_A": agg(a_rows), "aggregate_B": agg(b_rows),
        "params": dev["params"],
        "per_board": [{k: (r6(v) if isinstance(v, float) else v) for k, v in p.items()} for p in dev["per_board"]],
    }


def control_check(rd: dict) -> dict:
    """Rule C1 on a reading of A = B. Pure."""
    c, n3, why = rd["conditions"], rd["numbers"]["3"], []
    why += [f"condition {k} fails on A = B" for k in ("2_not_worse", "4_no_regression", "5_same_conditions") if not c[k]]
    if c["3_improves"]:
        why.append("condition 3_improves holds on A = B")
    moved = [k for k in ("T2", "clean_pass", "clean_pass_steady", "T3")
             if n3[k]["n"] and any(n3[k][x] != 0 for x in ("mean", "lo", "hi"))]
    if moved or n3["wins"] or n3["losses"]:
        why.append(f"a difference that is not 0 on A = B: {moved}, wins {n3['wins']}, losses {n3['losses']}")
    c1 = bool(c["1_integrity_and_no_shorts"])
    want = "INCONCLUSIVE" if c1 else "REJECT"
    for role, w in rd["words_by_role"].items():
        if w["word"] != want or (not c1 and w["reason"] != COND1_ALONE):
            why.append(f"under the role {role} the word is {w['word']} ({w['reason']}), not {want}"
                       + ("" if c1 else f" with the reason '{COND1_ALONE}'"))
    return {"ok": not why, "condition_1_holds_on_the_champion's_own_rows": c1, "expected_word": want,
            "through_condition_1_alone": (not c1 and not why) or None, "why_not": why}


def cond1_detail(boards: list, runs: list, loaded: dict) -> list:
    """C2: every row of A on a board behind a failed condition 1."""
    out = []
    for b in boards:
        per = []
        for run in runs:
            for r in loaded[run][0]:
                if r["board"] == b:
                    t = r.get("tiers") or {}
                    per.append({"run": run, "P0_ok": bool(r.get("P0_ok")), "T0": t.get("T0_integrity_ok"),
                                "T1": t.get("T1_shorts"), "flags": t.get("flags") or []})
        out.append({"board": b, "rows": len(per), "P0_fails_in": sum(not x["P0_ok"] for x in per),
                    "T0_fails_in": sum(x["T0"] is not True for x in per),
                    "T1_above_0_in": sum((x["T1"] or 0) > 0 for x in per), "A_rows": per})
    return out


def control_passed(c: dict, out: Path, bar_sha: str) -> dict:
    """C1's last sentence: the control a candidate cfg names, checked before any candidate row is read."""
    p = out / (c["control"] + ".json")
    if not p.exists():
        raise Stop(f"{c['control']}.json is missing: the control comes before any candidate row")
    k = json.loads(p.read_text())
    if (k.get("mode"), k.get("suite"), (k.get("champion") or {}).get("bar"), (k.get("comparison") or {}).get("blob")) != (
            "control", c["suite"], {"file": c["bar"], "sha256": bar_sha}, G1["blob"]):
        raise Stop("the named control is not a control of this suite, bar file and comparison")
    if (k.get("rules") or {}).get("tool_sha256") != tool_sha():
        raise Stop("the named control was read by another version of this tool")
    if (k.get("control") or {}).get("ok") is not True:
        raise Stop("the named control does not show what rule C1 asks: no candidate row is read")
    return {"report": c["control"], "ok": True, "word": k.get("word"), "reason": k.get("reason"),
            "rules_sha256": (k.get("rules") or {}).get("sha256")}


def build(c: dict, cfg_sha: str, root: Path = ROOT, out: Path | None = None, repo: Path = ROOT):
    out = out or root
    md = out / (c["stem"] + ".md")
    if not md.exists():
        raise Stop(f"{c['stem']}.md is missing: run the rules step before any row is read")
    head = head_of(md.read_text())
    fixed = rules_fixed(c, cfg_sha, head, out)   # before any row is read
    cmp, src = g1_load(repo)                     # F1
    suite, ctl, cand = c["suite"], c["mode"] == "control", c.get("candidate") or {}
    suite_file = f"eval/suites/{suite}.json"
    for rel in (suite_file, c["bar"]):
        if not (root / rel).exists():
            raise Stop(f"{rel} is missing")
    suite_raw, bar_raw = (root / suite_file).read_bytes(), (root / c["bar"]).read_bytes()
    ids, ssha, bar = sorted(json.loads(suite_raw)["ids"]), sha(suite_raw), json.loads(bar_raw)
    if bar.get("suite") != suite or bar.get("suite_sha256") != ssha or c.get("suite_sha256", ssha) != ssha:
        raise Stop("the suite file is not the one the bar file and the cfg name")
    if (bar.get("release"), bar.get("evaluator"), bar.get("scorer")) != ("e7", "e7", "p1"):
        raise Stop("bar file: release, evaluator or scorer")
    b_runs = [e["id"] for e in bar.get("runs") or []]
    if not b_runs:
        raise Stop("the bar file names no run")
    b_loaded, meta_b = side_rows(champion_of(c), b_runs, c, ssha, ids, [], root)
    for e in bar["runs"]:
        if b_loaded[e["id"]][2] != e.get("rows_sha256"):
            raise Stop(f"{e['id']}: rows.jsonl is not the published file (sha256 of the bar file)")
    b_rows = [x for r in b_runs for x in D.tier_rows(b_loaded[r][0])]
    champion = {"name": champion_of(c), "runs": b_runs, "rows": len(b_rows),
                "bar": {"file": c["bar"], "sha256": sha(bar_raw)},
                "condition_5_fields": {k: v for k, v in meta_b.items() if k != "candidate"}}
    control = None
    if ctl:
        a_runs, a_loaded, meta_a, candidate = b_runs, b_loaded, dict(meta_b), None
    else:
        if c.get("control"):
            control = control_passed(c, out, sha(bar_raw))   # before any candidate row
        a_runs = cand["runs"]
        if cand["counts_by"] == "run_reports":
            _, per_run, _, _ = S.runs_of(cand, suite, ssha, c["pin"], ids, root)
            counts = {"by": "run_reports", "per_run": per_run}
        else:
            pe, problems = D.tool("place_e7"), []
            if pe.SUITE != suite:
                raise Stop(f"the composed record is {pe.SUITE}'s, not {suite}'s")
            pe.record(a_runs, problems, root)
            if problems:
                raise Stop("; ".join(problems[:4]))
            counts = {"by": "composed_record", "record": pe.RECORD}
        a_loaded, meta_a = side_rows(cand["id"], a_runs, c, ssha, ids, cand.get("partial_runs") or [], root)
        for run in a_runs:
            key = a_loaded[run][1].get("key") or {}
            if key.get("source") != cand["source"] or not str(key.get("commit") or "").startswith(cand["commit"]):
                raise Stop(f"{run}: not a run of {cand['id']} (source {cand['source']} at {cand['commit']})")
        candidate = {"id": cand["id"], "version": cand["version"], "commit": cand["commit"], "runs": a_runs,
                     "rows": sum(len(a_loaded[r][0]) for r in a_runs),
                     "rows_sha256": {r: a_loaded[r][2] for r in a_runs}, "counts": counts,
                     "condition_5_fields": {k: v for k, v in meta_a.items() if k != "candidate"}}
    a_rows = [x for r in a_runs for x in D.tier_rows(a_loaded[r][0])]
    main = reading(cmp, a_rows, b_rows, meta_a, meta_b, c["role"])
    rep = {
        "task": c["task"], "date": c["date"], "kind": "section 6 under comparison release g1, read from stored rows "
        "(no run, no promote decision, no hidden-test call)", "mode": c["mode"], "suite": suite, "suite_sha256": ssha,
        "role": c["role"], "can_promote": c["role"] == "dev" and not ctl, "evaluator": "e7", "scorer": "p1",
        "comparison": src, "generated_by": ME, "rules": fixed, "rules_text": rules(c), "knew": c["knew"],
        "champion": champion, "candidate": candidate,
        "word": main["word"], "reason": main["reason"], "words_by_role": main["words_by_role"],
        "conditions": main["conditions"], "clean_left_out": main["clean_left_out"],
        "condition_1_boards": cond1_detail(main["numbers"]["1"]["A_boards_with_T0_false_or_T1_not_0"], a_runs, a_loaded),
        "condition_4_boards": D.cond4_detail(main["numbers"]["4"]["of_them_not_clean_for_A"], a_runs, a_loaded),
        "reading": main,
    }
    if ctl:
        rep["control"] = control_check(main)
    else:
        first = reading(cmp, D.tier_rows(a_loaded[a_runs[0]][0]), b_rows, meta_a, meta_b, c["role"])
        rep["control_named"] = control
        rep["first_run_alone"] = {k: first[k] for k in ("word", "reason", "words_by_role", "conditions",
                                                         "clean_left_out", "numbers", "aggregate_A")}
        rep["first_run_alone_differs"] = first["word"] != main["word"] or first["conditions"] != main["conditions"]
    rep["limits"] = [
        "The rows are stored rows; nothing was routed or placed for this reading.",
        "Hardware in condition 5 is the pinned CPU count and the jobs only; load at run time is not compared.",
        f"Seeds a board: A {main['seeds_of_A_per_board']}, B {main['seeds_of_B_per_board']}; condition 4 holds A to "
        "'clean in every row it has' on the champion's always-clean boards.",
        "decide() sees a P0 failure only as the void row's T0 failure (P0 is no column of its own).",
    ]
    rep["not_written"] = NOT_WRITTEN
    return rep, head


def _iv(b: dict) -> str:
    return "n 0" if not b["n"] else f"{b['mean']:+.6f} [{b['lo']:+.6f}, {b['hi']:+.6f}] over {b['n']} boards"


def render(rep: dict) -> str:
    m, n, k = rep["reading"], rep["reading"]["numbers"], rep["conditions"]
    a, b, yn = m["aggregate_A"], m["aggregate_B"], (lambda x: "holds" if x else "FAILS")
    other = "guard" if rep["role"] == "dev" else "dev"
    A = "the champion's own rows (A = B)" if rep["mode"] == "control" else rep["candidate"]["id"]
    L = ["", "## Result", "",
         f"**{rep['word']}** ({rep['reason']}), {rep['suite']} read with the role {rep['role']}; this suite "
         f"{'can' if rep['can_promote'] else 'cannot'} read promote here. Under the role {other} (not the suite's "
         f"word): {rep['words_by_role'][other]['word']} ({rep['words_by_role'][other]['reason']}). Comparison "
         f"{rep['comparison']['release']}: {rep['comparison']['path']} at {rep['comparison']['commit']}, blob "
         f"{rep['comparison']['blob'][:12]}, GATE {m['gate']}.", "",
         "| 1 integrity, no shorts | 2 not worse | 3 improves | 4 no regression | 5 same conditions |",
         "|---|---|---|---|---|", "| " + " | ".join(yn(k[x]) for x in COND) + " |", "",
         f"- Sides: A = {A}, {len(m['per_board'])} boards, seeds a board {m['seeds_of_A_per_board']}; B = "
         f"{rep['champion']['name']}, runs {', '.join(rep['champion']['runs'])}, seeds a board "
         f"{m['seeds_of_B_per_board']}. Mean T2 {a['mean_T2']} against {b['mean_T2']}, clean share "
         f"{a['clean_pass_rate']} against {b['clean_pass_rate']}, T0 failures on {a['T0_failures']} against "
         f"{b['T0_failures']} boards.",
         f"- 1 (T0 true and T1 = 0 on every board of A): {yn(k[COND[0]])}; boards behind it: "
         f"{len(rep['condition_1_boards'])}."]
    for d in rep["condition_1_boards"]:
        L.append(f"  - {d['board']}: P0 fails in {d['P0_fails_in']}, T0 fails in {d['T0_fails_in']}, T1 above 0 in "
                 f"{d['T1_above_0_in']} of {d['rows']} rows (" + "; ".join(
                     f"{x['run']}: T0 {x['T0']}, T1 {x['T1']}" for x in d["A_rows"]) + ")")
    L += [f"- 2 (lower bounds at least {n['2']['needs_at_least']}): {yn(k[COND[1]])}; T2 {n['2']['T2_lower_bound']}; "
          f"clean share over B's {n['2']['clean_steady_boards']} steady boards {n['2']['clean_steady_lower_bound']} "
          f"(over all boards, not read by g1: {n['2']['clean_all_boards_lower_bound_not_read_by_g1']}); "
          f"clean_left_out ({len(rep['clean_left_out'])}): {', '.join(rep['clean_left_out']) or 'none'}.",
          f"- 3: {yn(k[COND[2]])}; T2 {_iv(n['3']['T2'])}; clean share {_iv(n['3']['clean_pass'])}; T3 "
          f"{_iv(n['3']['T3'])}; wins {n['3']['wins']}, losses {n['3']['losses']}, ties {n['3']['ties']} (by tier "
          f"{json.dumps(n['3']['per_tier'])}); loses none and wins one on T0..T3: {n['3']['dominates_t0_t3']}.",
          f"- 4: {yn(k[COND[3]])}; the champion is clean on every seed on {len(n['4']['B_clean_on_every_seed'])} "
          f"boards ({', '.join(n['4']['B_clean_on_every_seed']) or 'none'}); of them not clean for A: "
          f"{', '.join(n['4']['of_them_not_clean_for_A']) or 'none'}."]
    for d in rep["condition_4_boards"]:
        L.append(f"  - {d['board']}: " + "; ".join(
            f"{x['run']}: clean {x['clean']}, T2 {x['T2']}, T3 {x['T3']} {json.dumps(x['t3_kinds'])}" for x in d["A_rows"]))
    L.append(f"- 5: {yn(k[COND[4]])}; fields that differ: {n['5']['mismatch'] or 'none'} (evaluator, suite, suite "
             "sha256, budget, hardware, KiCad version through the adapter).")
    if rep["mode"] == "control":
        c = rep["control"]
        L += ["", "## The control (rule C1)", "",
              f"{'PASSED' if c['ok'] else '**FAILED**'}: on A = B conditions 2, 4 and 5 must hold, condition 3 must "
              f"not, every difference must be 0, and the word must be {c['expected_word']}"
              + ("" if c["condition_1_holds_on_the_champion's_own_rows"] else f" with the reason '{COND1_ALONE}' "
                 "(condition 1 fails on the champion's own rows: the boards above)") + "."
              + ("" if c["ok"] else " What it shows instead: " + "; ".join(c["why_not"]) + ". No candidate row may be "
                 "read with this tool.")]
    else:
        f, cn = rep["first_run_alone"], rep["control_named"]
        L += ["", f"- First run alone: {f['word']} ({f['reason']}); conditions {json.dumps(f['conditions'])}"
              + ("; DIFFERS from the word above." if rep["first_run_alone_differs"] else "; the same."),
              f"- Control named by the cfg: {cn['report'] + ' (passed: ' + str(cn['word']) + ')' if cn else 'none'}.",
              f"- Runs of A count by: {rep['candidate']['counts']['by']}."]
    L += ["", "## Limits", ""] + [f"- {x}" for x in rep["limits"]] + ["", f"Not written: {rep['not_written']}.", ""]
    return "\n".join(L)


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(prog=ME)
    ap.add_argument("step", choices=("rules", "run"))
    ap.add_argument("--cfg", required=True)
    ap.add_argument("--root")
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    root = Path(a.root).resolve() if a.root else ROOT
    out = Path(a.out).resolve() if a.out else root
    try:
        c, cfg_sha = cfg_load(a.cfg)
        if a.step == "rules":
            return fix_rules(c, cfg_sha, a.cfg, out)
        rep, head = build(c, cfg_sha, root, out)
    except Stop as e:
        print(json.dumps({"STOP": str(e)[:600]}))
        return 2
    new, jp, mp = json.loads(json.dumps(rep)), out / (c["stem"] + ".json"), out / (c["stem"] + ".md")
    ok = rep["control"]["ok"] if rep["mode"] == "control" else None
    line = {"suite": rep["suite"], "mode": rep["mode"], "role": rep["role"], "word": rep["word"],
            "reason": rep["reason"], "conditions": rep["conditions"],
            "condition_1_boards": len(rep["condition_1_boards"]), "clean_left_out": len(rep["clean_left_out"]),
            "control_ok": ok, "gate": rep["reading"]["gate"]}
    if a.check:
        same = jp.exists() and json.loads(jp.read_text()) == new
        print(json.dumps(dict(line, check=True, same_as_stored=same, written=False)))
        return 1 if not same else (3 if ok is False else 0)
    if jp.exists():
        print(json.dumps({"STOP": f"{jp.name} exists: a reading is written once (use --check)"}))
        return 2
    jp.write_text(json.dumps(rep, indent=1) + "\n")
    mp.write_text(head + render(rep))
    print(json.dumps(dict(line, written=True, report=c["stem"] + ".md")))
    return 3 if ok is False else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
