"""Run report of a SEARCH version on place-v2 under e7 / p1: ONE RUN, no comparison with any bar (pcb-n4o3).

usage: uv run python scoreboard/tools/place_v2_search_run.py N [--check]
N = the run number in CFG["runs"]. Writes scoreboard/reports/<date>-<version>-place-v2-e7-run<N>.json and .md.
--check rebuilds the report from the stored files and compares it with the stored JSON; it writes nothing.

A search is scored as a placer (eval.place_suite --source placer --commit 4caa5f9): 300 s for the search, then the
pinned router's 300 s on the board it returns. place_v2_version_run.py is loaded UNCHANGED (build, markdown, read_tsv:
the published placement-v4 reports regenerate from it as before); this module passes the search's CFG and adds what a
search needs and a placer does not:
- per board the setting the search returned, its trial count and seconds, from the last JSON line of
  <board>/place/placer.log. The line's "value" (the search's own view of its result) is never read here.
- check state0_boards_placed_equal_placement_v4: on every board where the search returned state 0 (the registered
  placement-v4 setting) the sha256 of the placed board equals placement-v4's in its run 1 on place-v2 (its 3 runs are
  equal on 35 of 35). It is the run's own witness, read before any score, that the code which ran is the search at
  4caa5f9 with its placer: TREE_RULING below.
- check placed_board_is_the_search_output: the scored placed board has the sha256 the search wrote for its output.
- check search_record_for_every_placer_ok_row: a row whose placer status is ok has a returned setting.
A board with no search record and a placer status other than ok (the search was stopped at the runner's cap) is a
result (P0 fails), named and not a failed check.

A RUN OF TWO REFEREE STEPS (CFG["split"]: run number -> last wave of the first step): the version tool's check
tree_one_commit_clean_eval asks for one commit over all waves, which such a run cannot have. For a listed run it is
replaced by the split_* checks (SPLIT_RULING's four conditions, from stored records: one commit in each step, the
paths a run executes from the main tree with the same git ids at both, every reading as written, the first half's
bytes unchanged, the plan's command, no other job); its own value stays in the report's split_run block. A run that
is not listed keeps the version tool's check.
"""
import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
_s = importlib.util.spec_from_file_location("place_v2_version_run",
                                            Path(__file__).resolve().parent / "place_v2_version_run.py")
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)

CFG = {"version": "joint-search-v2", "commit": "4caa5f9", "bead": "pcb-n4o3",
       "rec": "runs/referee/joint-search-v2-place-v2", "wave_size": 3, "start_below": 6.0, "loaded_above": 20.0,
       "gap_s": 60, "state0": "v4-spread2", "state0_ref": "placement-v4-place-v2-e7-r1",
       # run number -> (run id, date of the report); a run step adds its line
       "runs": {1: ("joint-search-v2-place-v2-e7-r1", "2026-10-12"),
                2: ("joint-search-v2-place-v2-e7-r2", "2026-10-13"),
                3: ("joint-search-v2-place-v2-e7-r3", "2026-10-13")},
       # run number -> the last wave of the run's FIRST Referee step (the lead ordered two steps a run)
       "split": {1: 6, 2: 6, 3: 6}}
# what a place_suite call executes from the main tree (the search and the pinned router run from checked archives)
MAIN_TREE_PATHS = ("eval", "tools", "pyproject.toml", "uv.lock")
REPLACED_ON_A_SPLIT_RUN = ("tree_one_commit_clean_eval",)
COUNTED = ("placed.kicad_pcb", "routed.kicad_pcb")
SPLIT_RULING = ("Referee's ruling on a run of two steps (bd note on pcb-n4o3, 2026-10-12, written before wave 1 of run "
                "1, when no row existed; accepted by the lead at REVIEW c20261012-152639): a run split over two "
                "Referee steps is ONE RUN when (1) every wave's checks pass in both steps and the step-start check "
                "passes at the start of each step, (2) the first step's counted files and its rows are the same "
                "bytes afterwards, (3) the plan and the load rule are the same in both steps, (4) nothing else "
                "routes during a wave; otherwise the run is set aside unread and run again whole")
SPLIT_AFTER_SCORE = ("the version tool's check tree_one_commit_clean_eval asks for ONE commit over all 12 waves. A run "
                     "of two steps cannot have that (the driver commits between the steps), and I did not see it "
                     "when I wrote the ruling. The first build of run 1's report (2026-10-12, after wave 12) "
                     "therefore read complete false with that one check failed, and it printed the run's mean T2 "
                     "and clean count. The split checks were written only after that. They read commit ids, git "
                     "tree ids, file hashes and recorded readings, never a row or a score; they hold what the "
                     "ruling of before wave 1 names, and the replaced check's own value stays in this block. For "
                     "the lead to overrule")
TREE_RULING = ("Referee's ruling of pcb-n4o3 step 0 (bd note 2026-10-12, before any score): the runs count from the "
               "main tree, whose router/ moves between the runs, because a run executes none of it: no module under "
               "eval/ imports router/; the search runs from the git archive of 4caa5f9 (router/, eval/, tools/, "
               "pyproject.toml, uv.lock: 127 files, checked blob for blob at every wave) and starts its placer, its "
               "own copy of the pinned router and its value from that same tree; router/fr_keepout at 4caa5f9 is "
               "f5d8428's file for file; the suite's pinned router runs from its own checked archive; and on every "
               "board where the search returns state 0 the placed board must equal placement-v4's by sha256")
SEARCH_NOTE = ("a search scored as a placer: the search gets the placer's 300 s (it routes its candidate placements "
               "itself, with the pinned router's code at its own commit), then the pinned router gets 300 s on the "
               "board the search returned")


def last_line(text: str) -> dict:
    """The search's closing record: the last line of placer.log that is a JSON object ({} when there is none)."""
    for ln in reversed(text.splitlines()):
        if ln.startswith("{"):
            try:
                x = json.loads(ln)
            except ValueError:
                continue
            if isinstance(x, dict):
                return x
    return {}


def search_block(ids: list, rows: list, logs: dict, ref_placed: dict, cfg: dict = CFG) -> dict:
    """logs = {board: last_line(...)}; ref_placed = {board: sha256 of the reference run's placed board}.
    Reads "returned", "trials" (their number), "seconds" and "out_sha" only."""
    by = {r["board"]: r for r in rows}
    per, counts, no_rec, no_rec_ok, s0_differ, out_differ, other_same = [], {}, [], [], [], [], []
    for b in ids:
        if b not in by:
            continue
        placed = (by[b].get("sha256") or {}).get("placed")
        rec = logs.get(b) or {}
        name = rec.get("returned")
        same = bool(placed) and placed == ref_placed.get(b)
        if not name:
            no_rec.append(b)
            if (by[b].get("placer") or {}).get("status") == "ok":
                no_rec_ok.append(b)
        else:
            counts[name] = counts.get(name, 0) + 1
            if not placed or rec.get("out_sha") != placed:
                out_differ.append(b)
            if name == cfg["state0"] and not same:
                s0_differ.append(b)
            if name != cfg["state0"] and same:
                other_same.append(b)
        per.append({"board": b, "returned": name, "trials": len(rec.get("trials") or []),
                    "search_s": rec.get("seconds"), "placed_equals_reference": same})
    return {"state0": cfg["state0"], "reference_run": cfg["state0_ref"], "returned_counts": counts,
            "returned_state0": counts.get(cfg["state0"], 0),
            "returned_another_setting": sum(v for k, v in counts.items() if k != cfg["state0"]),
            "no_search_record": no_rec, "state0_boards_that_differ_from_reference": s0_differ,
            "placed_not_the_search_output": out_differ,
            "another_setting_with_the_reference_board (information)": other_same,
            "checks": {"state0_boards_placed_equal_placement_v4": not s0_differ,
                       "placed_board_is_the_search_output": not out_differ,
                       "search_record_for_every_placer_ok_row": not no_rec_ok},
            "boards": per}


def add_search(rep: dict, sb: dict) -> dict:
    """The version tool's report with the search block, its three checks and the ruling; rows gain the setting."""
    rep = dict(rep)
    per = {x["board"]: x for x in sb["boards"]}
    rep["rows"] = [{**r, "returned": per.get(r["board"], {}).get("returned"),
                    "search_trials": per.get(r["board"], {}).get("trials")} for r in rep["rows"]]
    rep["checks"] = {**rep["checks"], **sb["checks"]}
    rep["checks_failed"] = [c for c, v in rep["checks"].items() if not v]
    rep["complete_run_for_the_verdict"] = not rep["checks_failed"]
    rep["search"] = {k: v for k, v in sb.items() if k not in ("checks", "boards")}
    rep["search_note"] = SEARCH_NOTE
    rep["tree"] = {**rep["tree"], "ruling": TREE_RULING}
    return rep


def counted(rel: str) -> bool:
    """The split ruling's counted files: in a board's folder the placed board, the routed board and every .json."""
    p = rel.split("/")
    return len(p) == 2 and (p[1] in COUNTED or p[1].endswith(".json"))


def _reading_ok(x, keys: tuple = ()) -> bool:
    return isinstance(x, dict) and x.get("not_as_written") == [] and all(x.get(k) == v for k, v in keys)


FULL_KEYS = (("tree_rule_ok", True), ("status_eval_router", ""), ("search_tree_not_commit", []),
             ("search_fr_keepout_not_the_pins", []))


def split_block(last: int, names: list, waves: dict, steps: list, pres: dict, fulls: list, witness: dict,
                rows_bytes: bytes, counted_now: dict, tree_ids: dict, plan_cmd: str, meta_cmd) -> dict:
    """The four conditions of SPLIT_RULING from stored records. waves = the tree record's waves; steps = the two
    step-start check readings; pres = {wave: pre reading}; fulls = the full readings; witness = the first half's
    hashes (written once after its last wave); counted_now = {file: sha256} of the first half's counted files now;
    tree_ids = {commit: {path: git id}}. Reads no row: rows_bytes is hashed, never parsed."""
    first, second = names[:last], names[last:]
    cs = [sorted({str((waves.get(w) or {}).get("tree_commit")) for w in part}) for part in (first, second)]
    commits = cs[0] + [c for c in cs[1] if c not in cs[0]]
    ids = [tree_ids.get(c) or {} for c in commits]
    step_bad = [i + 1 for i, part in enumerate((first, second))
                if not (i < len(steps) and _reading_ok(steps[i]) and len(cs[i]) == 1
                        and str(steps[i].get("head")) == cs[i][0]
                        and str(steps[i].get("time")) < str((waves.get(part[0]) or {}).get("pre_time")))]
    pre_bad = [w for w in names if not _reading_ok(pres.get(w))]
    by_label = {f.get("label"): f for f in fulls if isinstance(f, dict)}
    full_bad = [w for w in names[last - 1:] if not _reading_ok(by_label.get(f"after-{w}"), FULL_KEYS)]
    jobs = [w for w in names if (pres.get(w) or {}).get("jobs_running") != []]
    old = witness.get("rows_prefix") or {}
    head = rows_bytes[:old.get("bytes") or 0]
    prefix_same = bool(old) and old == {"bytes": len(head), "lines": head.count(b"\n"),
                                        "sha256": hashlib.sha256(head).hexdigest()}
    then = {k: v for k, v in (witness.get("sha256") or {}).items() if counted(k)}
    changed = sorted(k for k in set(then) | set(counted_now) if then.get(k) != counted_now.get(k))
    t = [[(waves.get(p[0]) or {}).get("pre_time"), (waves.get(p[-1]) or {}).get("post_time")] for p in (first, second)]
    mins = [round((V.sec(b) - V.sec(a)) / 60, 1) if a and b else None for a, b in t]
    return {"last_wave_of_step_1": last,
            "steps": [{"waves": f"{p[0]} to {p[-1]}", "commit": cs[i], "first_pre": t[i][0], "last_post": t[i][1],
                       "min": mins[i], "step_start_check": (steps[i] or {}).get("time") if i < len(steps) else None}
                      for i, p in enumerate((first, second))],
            "between_the_steps_min": round((V.sec(t[1][0]) - V.sec(t[0][1])) / 60, 1) if t[1][0] and t[0][1] else None,
            "main_tree_paths": list(MAIN_TREE_PATHS), "main_tree_ids": {c: tree_ids.get(c) for c in commits},
            "step_start_check_not_passed": step_bad, "pre_readings_not_as_written": pre_bad,
            "full_readings_missing_or_not_as_written": full_bad, "waves_with_another_job_at_the_start": jobs,
            "first_half": {"witness_written": witness.get("time"), "boards": witness.get("boards"),
                           "counted_files": len(then), "counted_changed": changed, "rows_prefix": old,
                           "rows_prefix_same": prefix_same},
            "checks": {
                "split_one_commit_in_each_step": len(cs[0]) == 1 and len(cs[1]) == 1,
                "split_every_wave_clean_eval_and_tree_rule": all(
                    v.get("status_porcelain_eval") == "" and v.get("post_tree_clean") is True
                    and (v.get("same_eval_tree_as_release") is True or v.get("tree_rule_ok") is True)
                    for v in ((waves.get(w) or {}) for w in names)),
                "split_main_tree_paths_equal_at_the_steps_commits": bool(ids) and all(
                    i == ids[0] and set(i) == set(MAIN_TREE_PATHS) and all(i.values()) for i in ids),
                "split_step_start_check_passed_in_both_steps": not step_bad,
                "split_every_pre_and_full_reading_as_written": not pre_bad and not full_bad,
                "split_first_half_bytes_unchanged": prefix_same and bool(then) and not changed
                and old.get("lines") == witness.get("boards") == last * CFG["wave_size"],
                "split_command_is_the_plans": bool(plan_cmd) and plan_cmd.split() == list(meta_cmd or []),
                "split_no_other_job_at_a_wave_start": not jobs}}


def add_split(rep: dict, sb: dict) -> dict:
    """A run of two steps: the version tool's one-commit check gives way to the split checks; its value is kept."""
    rep = dict(rep)
    old = {k: rep["checks"][k] for k in REPLACED_ON_A_SPLIT_RUN if k in rep["checks"]}
    rep["checks"] = {**{k: v for k, v in rep["checks"].items() if k not in old}, **sb["checks"]}
    rep["checks_failed"] = [c for c, v in rep["checks"].items() if not v]
    rep["complete_run_for_the_verdict"] = not rep["checks_failed"]
    rep["split_run"] = {**{k: v for k, v in sb.items() if k != "checks"}, "ruling": SPLIT_RULING,
                        "replaced_check": {**old, "replaced_by": sorted(sb["checks"]), "note": SPLIT_AFTER_SCORE}}
    return rep


def git_ids(commits: list) -> dict:
    out: dict = {}
    for c in commits:
        out[c] = {}
        for p in MAIN_TREE_PATHS:
            r = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", "--quiet", f"{c}:{p}"],
                               capture_output=True, text=True)
            out[c][p] = r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None
    return out


def read_split(run_id: str, last: int, ids: list, tree: dict, meta: dict) -> dict:
    """The stored records of a run of two steps -> split_block. Hashes files; parses no row."""
    rec, run = ROOT / CFG["rec"], ROOT / "runs/eval" / run_id / V.SUITE
    load = lambda name: json.loads((rec / name).read_text())  # noqa: E731
    waves = {w: v for w, v in (tree.get("waves") or {}).items() if w != "summary"}
    names = [str(i) for i in range(1, -(-len(ids) // CFG["wave_size"]) + 1)]
    now_rec = load(f"{run_id}.record.json")["checks"]
    steps = [load(f"{run_id}.record.half1.json")["checks"].get("check"), now_rec.get("check")]
    fulls = [json.loads(x) for x in (rec / f"{run_id}.full.jsonl").read_text().splitlines() if x.strip()]
    now = {}
    for b in ids[:last * CFG["wave_size"]]:
        for f in sorted(x for x in (run / b).iterdir() if x.is_file() and not x.is_symlink()):
            if counted(f"{b}/{f.name}"):
                now[f"{b}/{f.name}"] = hashlib.sha256(f.read_bytes()).hexdigest()
    commits = sorted({str(v.get("tree_commit")) for v in waves.values()})
    return split_block(last, names, waves, steps, {w: now_rec.get(f"pre-{w}") for w in names}, fulls,
                       load(f"{run_id}.half.sha.json"), (run / "rows.jsonl").read_bytes(), now, git_ids(commits),
                       load("plan.json").get("cmd", ""), (meta.get("key") or {}).get("cmd"))


def markdown(rep: dict) -> str:
    s = rep["search"]
    other = {k: v for k, v in sorted(s["returned_counts"].items()) if k != s["state0"]}
    d = s["state0_boards_that_differ_from_reference"]
    L = V.markdown(rep).rstrip("\n").split("\n")
    L[-1:-1] = [
        f"- Scored as a placer: {rep['search_note']}.",
        f"- Search: state 0 ({s['state0']}) returned on {s['returned_state0']} of {rep['n']} boards, another setting "
        f"on {s['returned_another_setting']} ({other or 'none'}); no search record: "
        f"{', '.join(s['no_search_record']) or 'none'}.",
        f"- Placed boards on the state-0 boards equal to {s['reference_run']}'s by sha256: "
        f"{'all' if not d else 'NO (differ: ' + ', '.join(d) + ')'}; the scored board is the search's output on "
        f"{'every board' if not s['placed_not_the_search_output'] else 'NOT every board'}.",
        f"- {rep['tree']['ruling']}."]
    if "split_run" in rep:
        sp = rep["split_run"]
        a, b = sp["steps"]
        bad = [c for c in rep["checks_failed"] if c.startswith("split_")]
        L[-1:-1] = [
            f"- A RUN OF TWO REFEREE STEPS: waves {a['waves']} at commit {', '.join(x[:7] for x in a['commit'])} "
            f"({a['first_pre']} to {a['last_post']}, {a['min']} min), waves {b['waves']} at "
            f"{', '.join(x[:7] for x in b['commit'])} ({b['first_pre']} to {b['last_post']}, {b['min']} min); "
            f"{sp['between_the_steps_min']} min between the steps are inside the wall time above. {sp['ruling']}.",
            f"- Split checks ({len(sp['replaced_check']['replaced_by'])}): {'all hold' if not bad else 'FAILED: ' + ', '.join(bad)}"
            f" (one commit in each step; {', '.join(sp['main_tree_paths'])} with the same git ids at the steps' "
            f"commits; the first half's {sp['first_half']['counted_files']} counted files and its rows "
            f"({sp['first_half']['rows_prefix'].get('lines')} lines) unchanged since {sp['first_half']['witness_written']}"
            f": {'yes' if not sp['first_half']['counted_changed'] and sp['first_half']['rows_prefix_same'] else 'NO'}).",
            "- Replaced on this run: " + ", ".join(f"{k} (reads {v})" for k, v in sp["replaced_check"].items()
                                                  if k in REPLACED_ON_A_SPLIT_RUN)
            + f". Why, and when: {sp['replaced_check']['note']}."]
    return "\n".join(L) + "\n"


def main(argv: list) -> int:
    n, check = int(argv[0]), "--check" in argv
    if n not in CFG["runs"]:
        print(json.dumps({"stop": f"run {n} is not in CFG['runs']: a run step adds its line first"}))
        return 2
    run_id, date = CFG["runs"][n]
    run = ROOT / "runs/eval" / run_id / V.SUITE
    man = (ROOT / "eval/suites/place-v2.json").read_bytes()
    ids = json.loads(man)["ids"]
    rows = [json.loads(x) for x in (run / "rows.jsonl").read_text().splitlines() if x.strip()]
    e0, logs = {}, {}
    for r in rows:
        want = ["p0_drc.json"] + (["routed_drc.json", "router.log"] if r.get("P0_ok") else [])
        miss = [f for f in want if not (run / r["board"] / f).is_file()]
        if miss:
            e0[r["board"]] = miss
        log = run / r["board"] / "place/placer.log"
        logs[r["board"]] = last_line(log.read_text(errors="replace")) if log.is_file() else {}
    loads = [json.loads(x) for x in (ROOT / CFG["rec"] / "loads.jsonl").read_text().splitlines() if x.strip()]
    ref_rows = (ROOT / "runs/eval" / CFG["state0_ref"] / V.SUITE / "rows.jsonl").read_text().splitlines()
    ref = {r["board"]: (r.get("sha256") or {}).get("placed") for r in (json.loads(x) for x in ref_rows if x.strip())}
    meta, tree = json.loads((run / "meta.json").read_text()), json.loads((run / "tree_record.json").read_text())
    rep = V.build(run_id, n, rows, json.loads((run / "summary.json").read_text()), meta, tree,
                  loads, ids, hashlib.sha256(man).hexdigest(), V.read_tsv(ROOT / "runs/state/load.tsv"), e0, cfg=CFG)
    rep = add_search(rep, search_block(ids, rows, logs, ref))
    if n in CFG["split"]:
        rep = add_split(rep, read_split(run_id, CFG["split"][n], ids, tree, meta))
    out = ROOT / "scoreboard/reports" / f"{date}-{CFG['version']}-place-v2-e7-run{n}.json"
    if check:
        same = out.exists() and json.loads(out.read_text()) == json.loads(json.dumps(rep))
        print(json.dumps({"check": "same" if same else "DIFFERENT", "report": str(out.relative_to(ROOT))}))
        return 0 if same else 1
    out.write_text(json.dumps(rep, indent=1) + "\n")
    out.with_suffix(".md").write_text(markdown(rep))
    print(json.dumps({"report": str(out.relative_to(ROOT)), "run": run_id, "n": rep["n"], "P0_pass": rep["P0_pass"],
                      "mean_T2": rep["mean_T2"], "clean": rep["clean"], "stop_rows": rep["stop_rows"],
                      "returned_counts": rep["search"]["returned_counts"],
                      "longest_router": rep["longest_router"], "longest_search": rep["longest_placer"],
                      "wall_min": rep["wall"]["wall_min"], "loaded_waves": rep["load"]["loaded_waves"],
                      "checks": len(rep["checks"]), "checks_failed": rep["checks_failed"],
                      "complete": rep["complete_run_for_the_verdict"]}))
    return 0 if not rep["checks_failed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
