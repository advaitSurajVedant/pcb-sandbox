#!/usr/bin/env python3
"""The Gain rules on a placement suite from stored rows, with the two sides as arguments (pcb-9hh6 part 1).

gain_place_v2_e7.py with a cfg file in place of its fixed sides. That tool is loaded as a private copy (and through it
gain_place_p1.py and noise_place_p1.py); its report_rows_differ(), waves_problems(), new_failures() and own_floor() and
gain_place_p1's gain(), t2(), clean() and fails() are used unchanged. Two modes:
- VERDICT (side = the suite's bar file): the key line_gain, as gain_place_v2_e7.py writes it;
- COMPARISON (side = 3 run ids of another version): the same Gain rules' numbers with that side's mean as the bar and
  its per-board spread from its own runs, under the key comparison_gain with the label LABEL; no key line_gain.
The guard is the lead's ruling of REVIEW c20261012-110532: a P0 failure on any candidate row = no; a T0 or T1 failure
on a candidate row is NEW unless the side fails the same tier on that board in every one of its runs; a new one = no.

The arguments are one JSON file (--cfg). The rules step writes the report's head (the RULES section, made from the cfg
alone) and records the sha256 of the head, of the cfg and of this file; it opens no row. The run step stops unless all
three are the recorded ones. Reads stored rows and published files only: routes nothing, runs no placer, imports
nothing from eval/, and writes only <stem>.md, <stem>.json and the rules file (never the noise file or the bar).

usage: uv run python scoreboard/tools/gain_place_suite_e7.py rules --cfg FILE [--root DIR] [--out DIR]
       uv run python scoreboard/tools/gain_place_suite_e7.py run --cfg FILE [--root DIR] [--out DIR] [--check]
--root DIR: a made-up tree (every input and output under DIR). --out DIR: read the real tree, write under DIR.
exit 2 = a stop condition (nothing written, no number printed); exit 1 = --check found a stored file that differs.

cfg keys: task, line, mode (verdict | comparison), suite, bar, noise, pin, stem, rules_file, knew (list of sentences:
what I knew of the candidate's results when the rules were fixed), candidate {id, version, commit, source, runs,
run_reports, placed_ref {run number: run number whose placed boards it must equal}}, side {kind: bar} or
{kind: runs, id, version, commit, source, runs, run_reports, published_block (a key of the noise file whose runs
must be these, by id and rows sha256)}; optional: date, suite_sha256.
"""
from __future__ import annotations

import argparse
import datetime
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/gain_place_suite_e7.py"
LABEL = "a comparison, not a verdict and not a promotion"
RUNS = 3   # the rules' words ("clean in 3 of 3 runs") and the key names are written for 3 runs on each side
MARK_LINE = "<!-- results below this line are written by the tool; the text above is hashed -->"
RULING = "the lead's guard ruling of REVIEW c20261012-110532"


def _tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_gain_place_suite_e7",
                                                  Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


V = _tool("gain_place_v2_e7")   # a private copy; it loads its own private copies of the place-v1 tools
G, P = V.G, V.P
Stop, EPS, sha = G.Stop, G.EPS, V.sha
assert MARK_LINE.startswith(G.MARK)


def cfg_load(path) -> tuple:
    raw = Path(path).read_bytes()
    c = json.loads(raw)
    miss = [k for k in ("task", "line", "mode", "suite", "bar", "noise", "pin", "candidate", "side", "stem",
                        "rules_file", "knew") if k not in c]
    cand, side = c.get("candidate") or {}, c.get("side") or {}
    miss += [f"candidate.{k}" for k in ("id", "version", "commit", "source", "runs", "run_reports") if k not in cand]
    if side.get("kind") == "runs":
        miss += [f"side.{k}" for k in ("id", "version", "commit", "source", "runs", "run_reports") if k not in side]
    if miss:
        raise Stop(f"cfg: missing {miss}")
    if (c["mode"], side.get("kind")) not in (("verdict", "bar"), ("comparison", "runs")):
        raise Stop("cfg: the two modes are verdict with side.kind bar and comparison with side.kind runs")
    paths = [c["bar"], c["noise"], c["stem"], c["rules_file"], *cand["run_reports"], *(side.get("run_reports") or [])]
    names = [c["suite"], *cand["runs"], *(side.get("runs") or [])]
    if any(Path(p).is_absolute() or ".." in Path(p).parts for p in paths) or any("/" in x or ".." in x for x in names):
        raise Stop("cfg: a path that is absolute or holds '..', or a suite or run id that holds '/'")
    if not isinstance(c["knew"], list) or not c["knew"]:
        raise Stop("cfg: knew must be a list of sentences (what was known of the candidate's results)")
    return c, sha(raw)


def side_name(c: dict) -> str:
    return (c["side"].get("word") or "the grid") if c["side"]["kind"] == "bar" else c["side"]["id"]


def vs_of(c: dict) -> str:
    s = c["side"]
    if s["kind"] == "bar":
        return f"grid packing + the pin (bar {c['bar']}, p1 beside e7, {c['suite']})"
    return (f"{s['id']} ({s['version']} at {s['commit']}; its {len(s['runs'])} runs {', '.join(s['runs'])}; p1 beside "
            f"e7, {c['suite']})")


def rules_text(c: dict) -> str:
    """The report's head, from the cfg alone (no row, no bar, no noise file is opened)."""
    cand, side, comp = c["candidate"], c["side"], c["mode"] == "comparison"
    cid, sn, key = cand["id"], side_name(c), "comparison_gain" if comp else "line_gain"
    L = [f"# {cid} against {sn} on {c['suite']} under e7: "
         + ("a comparison from stored rows" if comp else "line_gain from stored rows"), ""]
    if comp:
        L += [f"LABEL: {LABEL}. This report holds the key comparison_gain and no key line_gain.", ""]
    L += [f"## RULES (written and hashed before the tool read any {cid} row)", "",
          f"Task {c['task']}, line {c['line']}. Tool: {ME} (its sha256, this head's and the cfg file's are recorded in",
          f"{c['rules_file']}; the run step stops unless all three are the recorded ones). The definitions are those of",
          "placement-v4's place-v2 verdict (scoreboard/tools/gain_place_v2_e7.py; gain_place_p1.gain(), t2(), clean() and",
          f"fails() are loaded unchanged), with the sides as arguments and the guard read by {RULING}.", "",
          "What I knew of the candidate's results when this section was fixed:"]
    L += [f"- {x}" for x in c["knew"]]
    L += ["", "Inputs:", f"- suite: eval/suites/{c['suite']}.json; floor: {c['noise']} (groups.real.noise_floor ="
          " floors.champion_grid, the suite's published floor); bar file: " + c["bar"] + ";",
          f"- candidate: {cid} ({cand['version']}, source {cand['source']} at {cand['commit']}); its runs: "
          + ", ".join(cand["runs"]) + "; run reports: " + ", ".join(cand["run_reports"]) + ";"]
    if comp:
        L += [f"- side: {sn} ({side['version']}, source {side['source']} at {side['commit']}); its runs: "
              + ", ".join(side["runs"]) + "; run reports: " + ", ".join(side["run_reports"])
              + (f"; they must be the runs published in the noise file's block {side['published_block']} (id and rows "
                 "sha256)." if side.get("published_block") else ".")]
    else:
        L += ["- side: the bar file's boards (T2 as published, clean by run), the bar's runs for the guard, and the "
              "noise file's boards.<id>.T2_spread and marked_for_load."]
    L += ["", "Stop conditions (checked before any comparison; a stop writes no report and prints no number):",
          "- this head, the cfg file or the tool is not the one whose sha256 was recorded;",
          "- the suite file is not the one the bar file and the noise file name (sha256), or they name another release,",
          "  evaluator (e7) or scorer (p1); the floor differs between the bar file and the noise file;",
          f"- a side without exactly {RUNS} runs or a candidate without exactly {RUNS} runs (no reading from fewer);",
          "- a rows file that is missing, holds a board twice, lacks a board of the suite (the board is named) or holds",
          f"  another; a row or run key whose scorer is not p1, evaluator not e7 or inner router not {c['pin']};",
          "- a run that is not its version's (run key: source and commit); a run report that does not say 'complete",
          "  run for the verdict' with 0 failed checks, whose P0 count, mean T2 or clean count is not the rows', or whose",
          "  published lines differ from the rows (P0, T0, T1, T2, T3, clean per board);",
          "- a wave marked LOADED, or one that counts neither by the release tree nor by the suite's tree rule;",
          "- candidate.placed_ref: a board whose placed board (sha256) differs between the two named runs;"]
    if comp:
        L += ["- the side's runs are not the published ones of the named noise-file block (when one is named)."]
    else:
        L += ["- a bar rows file whose sha256 is not the published one; a bar value that is not the mean of the bar's",
              "  stored rows; the bar's P0 differing between its runs."]
    L += ["", "Values:",
          "- Every board of the suite counts (all real boards). A row that fails P0 has T2 = 0. Per board the candidate's",
          f"  T2 is the mean of its {RUNS} stored runs. Clean on a side = clean in {RUNS} of {RUNS} runs."]
    if comp:
        L += [f"- The side's T2 per board is the mean of its {RUNS} stored runs (not rounded); its spread per board is the",
              "  sample standard deviation of those T2 (rounded to 6 places); its mean T2 stands where the bar stands.",
              "- The floor is the suite's published floor. The side's own floor and the candidate's own floor (the noise",
              "  tool's arithmetic) are reported beside it with the rules whose yes or no differs under the largest."]
    else:
        L += ["- The side's T2 per board is the bar file's, its spread the noise file's. The candidate's own floor is",
              "  reported beside the suite's with the rules whose yes or no differs under the larger; the word is formed",
              "  with the suite's floor. The noise file and the bar file are not written."]
    L += ["", "Gain rules (program.md; gain_place_p1.gain()):",
          "- rule 1: the candidate's mean T2 minus the side's is at least the margin = the larger of the floor and",
          "  min(.01, a quarter of what the side's mean leaves to 1.0); a rise equal to the margin holds (1e-9);",
          f"- rule 2: at least 2 boards clean in {RUNS} of {RUNS} candidate runs and clean in no run of the side, and no board",
          f"  clean in any run of the side that is not clean in {RUNS} of {RUNS} candidate runs;",
          "- rule 3: at least one board up by .10 or more (mean T2) and no board down by more than the larger of .03 and",
          "  3 times its spread on the side.", "", "Guard (" + RULING + "):",
          f"- a P0 failure on any {cid} row ({RUNS} runs x the suite's boards) = no; the board and the failed check are",
          "  named;",
          f"- a T0 or T1 failure on a {cid} row is NEW unless {sn} fails the same tier on that board in every one of its",
          f"  {RUNS} runs. A new failure in any run = no. A failure that is not new does not decide; it is reported with",
          "  both sides' shorts by run. The word under the place-v1 tool's guard (any T0 or T1 row) is reported beside.",
          "", f"The word ({key}):",
          "- no when the guard fails; else 'not decided' when a board falls beyond its rule-3 bound (the lead orders the",
          "  re-run); else yes when at least one gain rule holds; else no."]
    if comp:
        L += [f"- It is {LABEL}: it says how the Gain rules' numbers read with {sn}'s {RUNS} runs in",
              "  the bar's place. It changes no line count, no best and no champion."]
    return "\n".join(L + ["", MARK_LINE]) + "\n"


def fix_rules(c: dict, cfg_sha: str, cfg_path: str, out: Path) -> int:
    """Write the head and record the three hashes, once. Opens no row."""
    p, md = out / c["rules_file"], out / (c["stem"] + ".md")
    for q in (p, md, out / (c["stem"] + ".json")):
        if q.exists():
            raise Stop(f"{q.name} exists: the rules are fixed once")
    head = rules_text(c)
    if V.head_of(head) != head:
        raise Stop("the generated head does not end at its marker line")
    for q in (p, md):
        q.parent.mkdir(parents=True, exist_ok=True)
    md.write_text(head)
    rec = {"task": c["task"], "tool": ME, "tool_sha256": sha(Path(__file__).read_bytes()), "cfg": str(cfg_path),
           "cfg_sha256": cfg_sha, "file": c["stem"] + ".md", "what": "the head of the .md up to and including the "
           "marker line", "time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "sha256": sha(head.encode())}
    p.write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(dict(rec, rules_lines=head.count("\n"), rows_opened=0)))
    return 0


def rules_fixed(c: dict, cfg_sha: str, head: str, out: Path) -> dict:
    p = out / c["rules_file"]
    if not p.exists():
        raise Stop(f"{c['rules_file']} is missing: run the rules step before any row is read")
    rec = json.loads(p.read_text())
    if rec.get("sha256") != sha(head.encode()):
        raise Stop("the report's head is not the text whose sha256 was recorded")
    if rec.get("cfg_sha256") != cfg_sha:
        raise Stop("the cfg file is not the one whose sha256 was recorded with the rules")
    if rec.get("tool_sha256") != sha(Path(__file__).read_bytes()):
        raise Stop("this tool is not the file whose sha256 was recorded with the rules")
    return {"file": c["rules_file"], "time": rec["time"], "sha256": rec["sha256"], "cfg_sha256": cfg_sha,
            "tool_sha256": rec["tool_sha256"]}


def read_rows(run: str, suite: str, ssha: str, pin: str, ids: list, root: Path):
    """The stored rows of one run, after the stop checks: ({board: row}, key, sha256 of the file, folder)."""
    d = root / "runs/eval" / run / suite
    if not (d / "rows.jsonl").exists() or not (d / "meta.json").exists():
        raise Stop(f"{run}: no rows file or no meta file for {suite}")
    raw = (d / "rows.jsonl").read_bytes()
    out = {}
    for x in raw.decode().splitlines():
        if x.strip():
            r = json.loads(x)
            if r["board"] in out:
                raise Stop(f"{run}: board twice: {r['board']}")
            out[r["board"]] = r
    miss, extra = sorted(set(ids) - set(out)), sorted(set(out) - set(ids))
    if miss or extra:
        raise Stop(f"{run}: {len(out)} rows for the suite's {len(ids)} boards; missing: {miss[:5]}; not the "
                   f"suite's: {extra[:5]}")
    key = json.loads((d / "meta.json").read_text())["key"]
    if (key.get("scorer") != "p1" or (key.get("inner_router") or {}).get("commit") != pin
            or key.get("manifest_sha256") != ssha):
        raise Stop(f"{run}: meta scorer, inner router or suite")
    for b, r in out.items():
        if (r.get("scorer"), r.get("evaluator"), (r.get("inner_router") or {}).get("commit")) != ("p1", "e7", pin):
            raise Stop(f"{run}: {b}: scorer {r.get('scorer')}, evaluator {r.get('evaluator')} or inner router")
    return out, key, sha(raw), d


def runs_of(who: dict, suite: str, ssha: str, pin: str, ids: list, root: Path):
    """A version's runs after the stop checks: (rows by run, per-run info, load by run, the first report's rule)."""
    rows, per_run, loads, rule = [], [], {}, None
    for run, rp_path in zip(who["runs"], who["run_reports"]):
        rs, key, s, d = read_rows(run, suite, ssha, pin, ids, root)
        if key.get("source") != who["source"] or not str(key.get("commit", "")).startswith(who["commit"]):
            raise Stop(f"{run}: not a run of {who['id']} (source {who['source']} at {who['commit']})")
        if not (root / rp_path).exists() or not (d / "tree_record.json").exists():
            raise Stop(f"{run}: no run report at {rp_path}, or no tree record in the run folder")
        rp = G.jl(root / rp_path)
        if rp.get("run_id") != run or rp.get("complete_run_for_the_verdict") is not True or rp.get("checks_failed"):
            raise Stop(f"{run}: its run report does not say 'complete run for the verdict' with 0 failed checks")
        bad = V.report_rows_differ(rs, rp)
        if bad:
            raise Stop(f"{run}: rows differ from the lines published in the run report: {bad[:5]}")
        rec = G.jl(d / "tree_record.json")
        wp = V.waves_problems(run, rec)
        if wp:
            raise Stop("; ".join(wp[:4]))
        waves = V.waves_of(rec)
        rel = [bool(w.get("same_eval_tree_as_release")) for w in waves.values()]
        info = {"run": run, "run_report": rp_path, "rows_sha256": s,
                "P0_pass": sum(bool(r.get("P0_ok")) for r in rs.values()),
                "T0_fails": sum("T0" in G.fails(r) for r in rs.values()),
                "mean_T2": G.r6(G.mean(G.t2(rs[b]) for b in ids)), "clean": sum(G.clean(r) for r in rs.values()),
                "boards_with_shorts": sorted(b for b in ids if "T1" in G.fails(rs[b])),
                "tree_commits": sorted({str(w.get("tree_commit"))[:7] for w in waves.values()}), "waves": len(waves),
                "counts_by": ("the release tree" if all(rel) else "the tree rule (place_v2_tree_rule.py)"
                              if not any(rel) else "the release tree or the tree rule, wave by wave")}
        if (info["P0_pass"], info["mean_T2"], info["clean"]) != (rp.get("P0_pass"), rp.get("mean_T2"), rp.get("clean")):
            raise Stop(f"{run}: the run report's P0 count, mean T2 or clean count is not the rows'")
        ld = rp.get("load") or {}
        rule = rule or ld.get("rule")
        loads[run] = {"load1_before_the_waves": ld.get("pre_load1_range"),
                      "load1_after_the_waves": ld.get("post_load1_range"), "loaded_waves": ld.get("loaded_waves"),
                      "holds": ld.get("holds"),
                      "load_file_samples": [v for _, v in sorted({(x[0], x[1]) for x in ld.get("samples") or []})]}
        rows.append(rs)
        per_run.append(info)
    return rows, per_run, loads, rule


def decide(res: dict, nf: dict, cid: str, vs: str) -> dict:
    """gain_place_v2_e7.decide() with the candidate's name and the side as arguments. Pure."""
    r1, r2, r3 = res["rule1"], res["rule2"], res["rule3"]
    hold, fall = res["rules_that_hold"], r3["fall_beyond_bound"]
    if nf["P0"]:
        lg = {"verdict": "no", "rule": f"guard: a P0 failure on a {cid} row (program.md: never a gain)"}
    elif nf["new_T0"] or nf["new_T1"]:
        lg = {"verdict": "no", "rule": f"guard: a new T0 or T1 failure on a {cid} row (program.md: never a gain)"}
    elif fall:
        lg = {"verdict": "not decided", "rule": "rule 3: a board falls beyond its bound; the lead orders the re-run"}
    elif hold:
        lg = {"verdict": "yes", "rule": " and ".join(hold) + f" (rule 1: mean T2 {r1['rise']:+.6f} against "
              f"{r1['threshold']:.6f}; rule 2: {len(r2['clean_on_candidate_3_of_3_not_on_bar_in_any_run'])} boards "
              f"newly clean, {len(r2['clean_on_bar_in_any_run_not_on_candidate_3_of_3'])} lost; rule 3: "
              f"{r3['up_by_.10_or_more']} boards up by .10 or more, {len(fall)} beyond the fall bound)"}
    else:
        lg = {"verdict": "no", "rule": "no gain rule holds"}
    lg["vs"] = vs
    return lg


def build(c: dict, cfg_sha: str, root: Path = ROOT, out: Path | None = None):
    out = out or root
    cand, side, suite, comp = c["candidate"], c["side"], c["suite"], c["mode"] == "comparison"
    cid, sn, vs, key = cand["id"], side_name(c), vs_of(c), "comparison_gain" if comp else "line_gain"
    md = out / (c["stem"] + ".md")
    if not md.exists():
        raise Stop(f"{c['stem']}.md is missing: run the rules step before any row is read")
    head = V.head_of(md.read_text())
    fixed = rules_fixed(c, cfg_sha, head, out)   # before any row is read
    suite_file = f"eval/suites/{suite}.json"
    for rel in (suite_file, c["bar"], c["noise"]):
        if not (root / rel).exists():
            raise Stop(f"{rel} is missing")
    suite_raw = (root / suite_file).read_bytes()
    ids, ssha = json.loads(suite_raw)["ids"], sha(suite_raw)
    bar, noise = G.jl(root / c["bar"]), G.jl(root / c["noise"])
    if not (ssha == bar["suite_sha256"] == noise["suite_sha256"]) or c.get("suite_sha256", ssha) != ssha:
        raise Stop("suite file is not the one the bar, the noise file and the cfg name")
    if (bar.get("release"), bar.get("evaluator"), bar.get("scorer"), noise.get("evaluator"),
            noise.get("scorer")) != ("e7", "e7", "p1", "e7", "p1"):
        raise Stop("bar or noise file: release, evaluator or scorer")
    f1 = noise["groups"]["real"]["noise_floor"]
    if f1 != noise["floors"]["champion_grid"] or f1 != bar["noise_floor"]:
        raise Stop("floor differs between the noise file and the bar file")
    n_side = len(bar["runs"]) if not comp else len(side["runs"])
    if (len(cand["runs"]), len(cand["run_reports"]), n_side) != (RUNS, RUNS, RUNS) or (
            comp and len(side["run_reports"]) != RUNS):
        raise Stop(f"{len(cand['runs'])} candidate runs against {n_side} of the side: the rules are written for "
                   f"{RUNS} runs on each side, no reading from fewer")
    ctx = (suite, ssha, c["pin"], ids, root)
    side_per_run, f3, gs = None, None, None
    if not comp:
        if bar["P0_differs_between_runs"]:
            raise Stop("the bar's P0 differs between runs: the 'grid places legally' split is not defined")
        srows = []
        for e in bar["runs"]:
            rs, _, s, _ = read_rows(e["id"], *ctx)
            if s != e["rows_sha256"]:
                raise Stop(f"{e['id']}: rows.jsonl is not the published file (sha256)")
            srows.append(rs)
        for b in ids:   # the bar as published is the mean of the bar's stored rows
            e = bar["boards"][b]
            if (abs(e["T2"] - G.mean(G.t2(g[b]) for g in srows)) > 1e-6
                    or abs(e["T2"] - G.mean(e["T2_by_run"])) > 1e-6
                    or e["clean_by_run"] != [G.clean(g[b]) for g in srows]):
                raise Stop(f"bar value of {b} is not the mean of the bar's {RUNS} stored rows")
        boards = bar["boards"]
        spread = {b: noise["boards"][b]["T2_spread"] for b in ids}
        marked = noise.get("marked_for_load") or {}
        bm = [set((marked.get(e["id"]) or {}).get("boards") or []) for e in bar["runs"]]
    else:
        srows, side_per_run, _, _ = runs_of(side, *ctx)
        blk = side.get("published_block")
        if blk:
            pub = [(e.get("id"), e.get("rows_sha256")) for e in (noise.get(blk) or {}).get("runs") or []]
            if pub != [(x["run"], x["rows_sha256"]) for x in side_per_run]:
                raise Stop(f"the side's runs are not the ones published in the noise file's block {blk}")
        st = {b: [G.t2(g[b]) for g in srows] for b in ids}
        boards = {b: {"T2": G.mean(st[b]), "T2_by_run": st[b], "clean_by_run": [G.clean(g[b]) for g in srows]}
                  for b in ids}
        spread = {b: G.r6(P.E5.sd(st[b]) or 0.0) for b in ids}
        bm = [set() for _ in srows]   # no wave of the side is LOADED (a stop condition)
        _, gs, f3, _ = V.own_floor(ids, srows, f1)
    crows, per_run, loads, load_rule = runs_of(cand, *ctx)
    placed = {b: [(run[b].get("sha256") or {}).get("placed") for run in crows] for b in ids}
    for n, ref in (cand.get("placed_ref") or {}).items():
        n, ref = int(n), int(ref)
        diff = [b for b in ids if placed[b][n - 1] is None or placed[b][n - 1] != placed[b][ref - 1]]
        if diff:
            raise Stop(f"run {n}: placed boards differ from run {ref}'s: {diff[:5]}")
    same_placed = sum(len(set(v)) == 1 and v[0] is not None for v in placed.values())

    cm = [set() for _ in crows]   # no candidate wave is LOADED (a stop condition)
    res = G.gain(ids, boards, spread, crows, f1, bm, cm)
    nf = V.new_failures(ids, srows, crows)
    word = decide(res, nf, cid, vs)
    old = dict(res["line_gain"], vs=vs)
    tab, gb, f2, _ = V.own_floor(ids, crows, f1)
    fs = [f for f in (f1, f2, f3) if f is not None]
    ratio = round(max(fs) / min(fs), 3)
    big = G.gain(ids, boards, spread, crows, max(fs), bm, cm)
    moved = [k for k in ("rule1", "rule2", "rule3") if big[k]["holds"] != res[k]["holds"]]
    floor_lead = (f"FOR THE LEAD: the floors differ by a factor {ratio} (the suite's {f1}, {cid}'s own {f2}"
                  + (f", {sn}'s own {f3}" if comp else "") + "); gain rules whose yes or no differs under the "
                  f"largest: {', '.join(moved) or 'none'}. The word is formed with the suite's floor."
                  ) if ratio > 2 or moved else None
    lead = []
    if old["verdict"] != word["verdict"]:
        lead.append(f"FOR THE LEAD: the two readings of the guard give different words. Under the place-v1 tool's "
                    f"guard (any T0 or T1 failure on a {cid} row) the word is {old['verdict'].upper()} "
                    f"({old['rule']}); under {RULING}, which forms this report's word, it is "
                    f"{word['verdict'].upper()}.")
    more = sorted({e["board"] for e in nf["not_new"] if e["tier"] == "T1"
                   and (e["candidate_T1"] or 0) > max(x or 0 for x in e["bar_T1_by_run"])})
    if more:
        lead.append("FOR THE LEAD: on " + ", ".join(more) + f" {cid} has more shorts in a run than {sn} in any of "
                    "its runs; the rule reads the failure, not the count (Guard section).")
    if floor_lead:
        lead.append(floor_lead)
    noisy = sorted(({"board": b, "T2_by_run": tab[b]["T2_by_run"], "spread": tab[b]["T2_spread"],
                     "clean_by_run": tab[b]["clean_by_run"], "clean_flips": tab[b]["clean_flips"]}
                    for b in ids if tab[b]["noisy"]), key=lambda x: -x["spread"])
    det = lambda r: (r.get("tiers") or {}).get("detail") or {}   # noqa: E731
    open_every = {b: [[det(run[b]).get("unconnected_legal"), det(run[b]).get("required")] for run in crows]
                  for b in ids if all(G.t2(run[b]) < 1 - EPS for run in crows)}
    r2 = res["rule2"]
    lost = {b: [{"run": run, "T2": G.t2(rs[b]), "T3": (rs[b].get("tiers") or {}).get("T3_drc_errors"),
                 "error_types": det(rs[b]).get("error_types"), "open": det(rs[b]).get("unconnected_legal")}
                for run, rs in zip(cand["runs"], crows)]
            for b in r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"]}
    cc = {b: [G.clean(run[b]) for run in crows] for b in ids}
    trees = ("Trees by run: " + "; ".join(f"run {i + 1}: {', '.join(x['tree_commits'])}, counts by {x['counts_by']}"
                                          for i, x in enumerate(per_run))
             + f". The placed boards of the {RUNS} runs are equal on {same_placed} of {len(ids)} boards (sha256).")
    if comp:
        for b, e in res["per_board"].items():
            e["bar_T2_by_run"] = [G.r6(x) for x in e["bar_T2_by_run"]]
    rep = {
        "id": Path(c["stem"]).name, "mode": c["mode"],
        "kind": ("comparison" if comp else "line_gain") + " from stored rows (no run)", "task": c["task"],
        "date": c.get("date") or datetime.date.today().isoformat(), "line": c["line"],
        "candidate": {k: cand[k] for k in ("id", "version", "commit", "runs")}, "suite": suite, "suite_sha256": ssha,
        "scorer": "p1", "evaluator": "e7", "suite_release_commit": bar.get("suite_release_commit"),
        "inner_router": f"fr-keepout v21 ({c['pin']}, 300 s, seed 0)",
        "rules": head[head.index("## RULES"):head.index(G.MARK)].strip(), "rules_fixed": fixed,
        "checks": {"rows_per_run": len(ids), "runs": len(srows) + len(crows), "side_rows_sha256_as_published":
                   True if not comp else (True if side.get("published_block") else None),
                   "scorer_p1_evaluator_e7_inner_router_pin_on_every_row": True,
                   "bar_equals_mean_of_its_rows": True if not comp else None,
                   "run_reports_complete_and_equal_to_the_rows": True,
                   "no_loaded_wave_and_every_wave_counts_by_a_tree_check": True,
                   "placed_ref": cand.get("placed_ref") or {}, "rules_head_cfg_and_tool_are_the_hashed_ones": True},
        key: dict(word, label=LABEL) if comp else word,
        ("comparison_word" if comp else "line_gain") + "_under_the_place_v1_tools_guard": old,
        "for_the_lead": lead,
        "guard": {"reading": "program.md: a P0 failure, or a NEW T0 or T1 failure (new unless " + sn + " fails the "
                             f"same tier on that board in every one of its {RUNS} runs), on any {cid} row",
                  "holds": not (nf["P0"] or nf["new_T0"] or nf["new_T1"]), "rows": len(crows) * len(ids),
                  "P0_failures": nf["P0"], "new_T0_failures": nf["new_T0"], "new_T1_failures": nf["new_T1"],
                  "failures_that_are_not_new": nf["not_new"],
                  "place_v1_tools_guard_holds": res["guard_holds"],
                  "place_v1_tools_guard_failures": res["guard_failures"]},
        "rule1": res["rule1"], "rule2": r2, "rule3": res["rule3"], "rules_that_hold": res["rules_that_hold"],
        "boards_up_down_same": res["boards_up_down_same"],
        "floors": {"suite_floor": f1, "candidate_own": f2, "side_own": f3, "ratio": ratio,
                   "candidate_se_diff": gb["se_diff"], "candidate_se_diff_run_means": gb["se_diff_run_means"],
                   "side_se_diff": gs["se_diff"] if gs else None,
                   "champion_se_diff": noise["groups"]["real"]["se_diff"], "gain_rules_use": "suite_floor",
                   "rules_that_differ_under_the_larger_floor": moved, "for_the_lead": floor_lead},
        "per_run": per_run,
        "over_the_3_runs": {"mean_T2": res["rule1"]["candidate_mean_T2"],
                            "P0_pass_by_run": [x["P0_pass"] for x in per_run],
                            "mean_T2_by_run": [x["mean_T2"] for x in per_run],
                            "clean_by_run": [x["clean"] for x in per_run],
                            "clean_in_3_of_3": sum(all(v) for v in cc.values()),
                            "clean_in_any_run": sum(any(v) for v in cc.values())},
        "noisy_boards": noisy, "noisy_count": len(noisy), "largest_spread": gb["max_board_spread"],
        "clean_flip_boards": gb["clean_flip_boards"],
        "open_in_every_run_open_of_required_by_run": open_every,
        "load": {"rule": load_rule, "by_run": loads},
        "trees": trees, "placed_boards_equal_in_the_3_runs": same_placed,
        "rule2_lost_detail": lost,
        "hidden_test": "not asked by this tool",
        "champions_json": "not touched by this tool", "evaluated_txt": "not touched by this tool",
        "per_board": res["per_board"], "generated_by": ME,
    }
    if comp:
        rep["label"] = LABEL
        rep["side"] = {"id": side["id"], "version": side["version"], "commit": side["commit"], "runs": side["runs"],
                       "mean_T2": res["rule1"]["bar_mean_T2"], "published_block": side.get("published_block"),
                       "per_run": side_per_run}
        rep["noise"] = {"file": c["noise"], "floor": f1,
                        "spread": f"{sn}'s own {RUNS} runs (sample sd of T2 per board, 6 places)"}
        # rule 2's own two lists stay in rule2 (it reads the side by 'any run'); these three read both sides alike
        sc = {b: sum(boards[b]["clean_by_run"]) for b in ids}
        rep["clean_runs_side_then_candidate_where_they_differ"] = {
            b: [sc[b], sum(cc[b])] for b in ids if sc[b] != sum(cc[b])}
        rep["became_clean_3_of_3_here_and_in_no_run_of_the_side"] = [b for b in ids if all(cc[b]) and sc[b] == 0]
        rep["became_unclean_3_of_3_on_the_side_and_in_no_run_here"] = [
            b for b in ids if sc[b] == RUNS and not any(cc[b])]
    else:
        p0fail = set(bar["P0_fail_in_every_run"])
        legal = G.gain(ids, boards, spread, crows, f1, bm, cm, only=set(ids) - p0fail)
        rep["bar"] = {"file": c["bar"], "mean_T2": bar["mean_T2"], "runs": [e["id"] for e in bar["runs"]],
                      "P0_fail_in_every_run": sorted(p0fail)}
        rep["noise"] = {"file": c["noise"], "floor": f1, "spread": "boards.<id>.T2_spread (the grid's)"}
        rep["informational_over_the_boards_the_grid_places_legally"] = {
            k: legal[k] for k in ("n", "rule1", "rule2", "rule3", "rules_that_hold", "boards_up_down_same")}
    return rep, head


def render(rep: dict) -> str:
    comp = rep["mode"] == "comparison"
    key = "comparison_gain" if comp else "line_gain"
    w, r1, r2, r3, g, fl, o = (rep[key], rep["rule1"], rep["rule2"], rep["rule3"], rep["guard"], rep["floors"],
                               rep["over_the_3_runs"])
    L = ["", "## Result", ""]
    if comp:
        L += [f"LABEL: {LABEL}.", ""]
    L += [f"{key}: " + json.dumps(w), "",
          f"- candidate {rep['candidate']['id']}: mean T2 {r1['candidate_mean_T2']} (by run {o['mean_T2_by_run']}), "
          f"P0 pass by run {o['P0_pass_by_run']}, clean by run {o['clean_by_run']}, clean in 3 of 3 on "
          f"{o['clean_in_3_of_3']} boards;",
          f"- side: mean T2 {r1['bar_mean_T2']}; floor {fl['suite_floor']} (the candidate's own {fl['candidate_own']}"
          + (f", the side's own {fl['side_own']}" if comp else "") + f", ratio {fl['ratio']}; rules that differ under "
          f"the largest: {fl['rules_that_differ_under_the_larger_floor'] or 'none'});",
          f"- rule 1 {'holds' if r1['holds'] else 'does not hold'}: rise {r1['rise']:+.6f} against the margin "
          f"{r1['threshold']:.6f};",
          f"- rule 2 {'holds' if r2['holds'] else 'does not hold'}: newly clean "
          f"{r2['clean_on_candidate_3_of_3_not_on_bar_in_any_run'] or 'none'}; lost "
          f"{r2['clean_on_bar_in_any_run_not_on_candidate_3_of_3'] or 'none'};",
          f"- rule 3 {'holds' if r3['holds'] else 'does not hold'}: {r3['up_by_.10_or_more']} boards up by .10 or "
          f"more; beyond the fall bound: {r3['fall_beyond_bound'] or 'none'};",
          f"- guard {'holds' if g['holds'] else 'FAILS'} over {g['rows']} rows: P0 failures {len(g['P0_failures'])}, "
          f"new T0 {len(g['new_T0_failures'])}, new T1 {len(g['new_T1_failures'])}, failures that are not new "
          f"{len(g['failures_that_are_not_new'])}; the word under the place-v1 tool's guard: "
          f"{rep[('comparison_word' if comp else 'line_gain') + '_under_the_place_v1_tools_guard']['verdict']};",
          f"- boards up, down, same: {rep['boards_up_down_same']}; noisy boards of the candidate: "
          f"{rep['noisy_count']} (largest spread {rep['largest_spread']}).", ""]
    for e in g["P0_failures"] + g["new_T0_failures"] + g["new_T1_failures"] + g["failures_that_are_not_new"]:
        L.append("- guard row: " + json.dumps(e))
    L += [f"- {x}" for x in rep["for_the_lead"]]
    L += ["", rep["trees"], "", "Per-board rows, the per-run records and the load readings are in the .json beside "
          f"this file (per_board, per_run, load). Written by {ME}; champions.json and evaluated.txt are not touched."]
    return "\n".join(L) + "\n"


def main(argv: list) -> int:
    ap = argparse.ArgumentParser(description="Gain rules on a placement suite from stored rows; sides by --cfg")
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
        print(json.dumps({"STOP": str(e)}))
        return 2
    comp = rep["mode"] == "comparison"
    key = "comparison_gain" if comp else "line_gain"
    texts = {c["stem"] + ".json": json.dumps(rep, indent=1) + "\n", c["stem"] + ".md": head + render(rep)}
    same = {}
    for rel, text in texts.items():
        p = out / rel
        if a.check:   # None = not written yet (after the rules step the .md holds only the head)
            unwritten = not p.exists() or (rel.endswith(".md") and p.read_text() == head)
            same[rel] = None if unwritten else p.read_text() == text
        else:
            p.write_text(text)
    r1, r2, r3, g, fl = rep["rule1"], rep["rule2"], rep["rule3"], rep["guard"], rep["floors"]
    print(json.dumps({"written": not a.check, "same_as_stored": same, "mode": rep["mode"], key: rep[key],
                      "old_guard_word": rep[("comparison_word" if comp else "line_gain")
                                            + "_under_the_place_v1_tools_guard"]["verdict"],
                      "guard": [g["holds"], len(g["P0_failures"]), len(g["new_T0_failures"]), len(g["new_T1_failures"]),
                                len(g["failures_that_are_not_new"])],
                      "rule1": [r1["holds"], r1["rise"], r1["threshold"]],
                      "rule2": [r2["holds"], len(r2["clean_on_candidate_3_of_3_not_on_bar_in_any_run"]),
                                len(r2["clean_on_bar_in_any_run_not_on_candidate_3_of_3"])],
                      "rule3": [r3["holds"], r3["up_by_.10_or_more"], len(r3["fall_beyond_bound"])],
                      "up_down_same": rep["boards_up_down_same"],
                      "floors": [fl["suite_floor"], fl["candidate_own"], fl["side_own"], fl["ratio"]],
                      "for_the_lead": len(rep["for_the_lead"])}))
    return 1 if any(v is False for v in same.values()) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
