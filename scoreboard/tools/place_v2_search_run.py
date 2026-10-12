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
"""
import hashlib
import importlib.util
import json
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
       "runs": {}}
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
    rep = V.build(run_id, n, rows, json.loads((run / "summary.json").read_text()),
                  json.loads((run / "meta.json").read_text()), json.loads((run / "tree_record.json").read_text()),
                  loads, ids, hashlib.sha256(man).hexdigest(), V.read_tsv(ROOT / "runs/state/load.tsv"), e0, cfg=CFG)
    rep = add_search(rep, search_block(ids, rows, logs, ref))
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
