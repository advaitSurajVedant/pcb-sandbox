#!/usr/bin/env python3
"""The section 6 gate on place-v1 from stored e7 rows (pcb-c674): placement-v4 and joint-search-v2, each against
grid packing. Nothing is routed, no eval/ file is edited, no hidden-test call, scoreboard/champions.json untouched.

The path: the released eval.compare.decide() reads place-v1 rows as stored (a row has "board" and "tiers"; a void row
has T0 false and T2 0). It cannot read the stored meta.json (none of its six condition-5 names is there) and no code
names a placement suite's role: both come from the adapter below (rules R3 and R5). The words are decide()'s own.

RULES (below) were fixed before any row was read for a decision: `rules` writes their hash, and the tool reads no row
until that file exists with the same hash.

Since pcb-sy38 step 0 (2026-10-13) the comparison is e7's own, read from git at fdd5eef and never from the eval/ of
the tree the tool runs in: R7_AMENDMENT_2 below, with its own hash file (step `amend2`; the ruling is
runs/referee/pcb-sy38/ruling-r7.md). The tree guard is as it was.
Rule R7 (which tree counts) has an amendment since release h2 (pcb-vb42, 2026-10-12): R7_AMENDMENT below, with its
own hash file; R7's text and the rules hash are unchanged. The published report is the record of the tree it was
built in: `--check` says whether a fresh build equals it but for the tree block.

usage: uv run python scoreboard/tools/decide_place_v1_e7.py rules      (writes the rules hash; reads no row)
       uv run python scoreboard/tools/decide_place_v1_e7.py amend      (writes the R7 amendment's hash; reads no row)
       uv run python scoreboard/tools/decide_place_v1_e7.py [--check]  (--check: one JSON summary, writes nothing)
exit 2 = a stop condition (nothing written).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ME = "scoreboard/tools/decide_place_v1_e7.py"
TASK = "pcb-c674"
SUITE, RELEASE, RELEASE_COMMIT = "place-v1", "e7", "fdd5eef"
SUITE_FILE = "eval/suites/place-v1.json"
BAR = "scoreboard/baselines/grid-e7-place-v1.json"
RULES_FILE = "runs/referee/place-v1-section6/rules.json"
STEM = "scoreboard/reports/2026-10-11-place-v1-e7-section6"
CHAMPION = {"name": "grid packing",
            "runs": ["grid-place-v1-p1-aa1-e7", "grid-place-v1-p1-aa2-e7", "grid-place-v1-p1-aa3-e7"]}
CANDIDATES = {
    "placement-v4": {"first": "placement-v4-place-v1-p1-e7",
                     "runs": ["placement-v4-place-v1-p1-e7", "placement-v4-place-v1-p1-aa2-e7",
                              "placement-v4-place-v1-p1-aa3-e7"]},
    "joint-search-v2": {"first": "joint-search-v2-place-v1-p1-e7",
                        "runs": ["joint-search-v2-place-v1-p1-e7", "joint-search-v2-place-v1-p1-rr-e7"]},
}
# eval/ files that may differ from e7's release commit in the tree this tool runs in: the release list and the five
# files of the place-v2 release (9bf28c5). eval.compare imports the standard library only and is none of them.
ALLOWED_EVAL_DIFF = {"eval/RELEASES", "eval/PROTOCOL.md", "eval/make_place_v2.py", "eval/suites/place-v2.json",
                     "eval/tests/test_p1_release.py", "eval/tests/test_place_v2.py"}
# Amendment of rule R7 (pcb-vb42, 2026-10-12; ruling runs/referee/pcb-vb42/ruling.md, older than this edit). R7's own
# text in RULES stays byte for byte (its hash is in RULES_FILE); the amendment has its own hash in AMEND_FILE.
H2_COMMIT = "d12108c"
H2_EVAL_DIFF = ("eval/holdout_place.py", "eval/tests/test_holdout_place.py")
LOADED_EVAL = ("eval/__init__.py", "eval/compare.py")  # every file of eval/ this tool loads
AMEND_FILE = "runs/referee/place-v1-section6/amendment-r7.json"
R7_AMENDMENT = (
    "R7 AMENDMENT (pcb-vb42, 2026-10-12; the Referee's ruling, made with no row read anew). Since release h2 "
    "(d12108c, the hidden-test path's stand-in for uv) eval/ may differ from e7's release commit fdd5eef also in "
    "eval/holdout_place.py and eval/tests/test_holdout_place.py, each only with the blob id it has at d12108c "
    "(h2's third file, eval/PROTOCOL.md, is in R7's list already). Why: this tool loads two files of eval/ and no "
    "more, eval/__init__.py and eval/compare.py (standard library only), and neither is an h2 file. Added with it, "
    "a check R7 only inferred from the names: both loaded files must have fdd5eef's blob ids in the tree the tool "
    "runs in. A blob id git does not give counts as wrong. R7's text, R1 to R6 and every word and number of the "
    "reading are untouched: the report must come out the same but for its tree block.")
# Second amendment of rule R7 (pcb-sy38 step 0, 2026-10-13; ruling runs/referee/pcb-sy38/ruling-r7.md, older than this
# edit). R7's text, its hash and the first amendment stay byte for byte; this one has its own hash in AMEND2_FILE.
AMEND2_FILE = "runs/referee/place-v1-section6/amendment2-r7.json"
R7_AMENDMENT_2 = (
    "R7 AMENDMENT 2 (pcb-sy38 step 0, 2026-10-13; the Referee's ruling runs/referee/pcb-sy38/ruling-r7.md, its "
    "content pre-ruled by the lead at PLAN c20261013-053427; made with no row read anew). The published place-v1 "
    "section-6 reading is the record of e7's comparison and is not read again under a later release of "
    "eval/compare.py (the accepted request comms/rfc/2026-10-11-promote-comparison-release.md, Verify 3: nothing "
    "scored or published again). So this tool no longer imports eval.compare from the tree it runs in: it reads "
    "eval/compare.py at e7's release commit fdd5eef from git (git show), checks that the bytes have the blob id "
    "862a345975ba8ca01c37fc1f9381cca435272440, and loads them from a file by path (scoreboard/tools/e7_compare.py; "
    "the file imports the standard library only). A blob git does not give, or bytes with another blob id, stop the "
    "tool. Reading place-v1 under a later comparison is a separate task the lead orders, with its own tool and "
    "report. R7's text, its hash, the first amendment, R1 to R6 and every word and number of the reading are "
    "untouched: the report must come out the same but for its tree block, which now also names the comparison's "
    "source. The tree guard (R7's list and the first amendment's checks) is not changed by this amendment: the "
    "record step of a release that edits eval/ still has to amend it before the tool runs in that tree.")
# Third amendment of rule R7 (pcb-sy38 step 2, 2026-10-13; rulings runs/referee/pcb-sy38/ruling-r7.md point 5 and
# ruling-step2.md sections 5 and 7, older than this edit). R7's text, its hash and the first two amendments stay byte
# for byte; this one has its own hash in AMEND3_FILE (step `amend3`, written once).
G1_COMMIT = "4507179"
G1_EVAL_FILES = ("eval/compare.py", "eval/tests/test_compare.py", "eval/PROTOCOL.md", "eval/tests/test_p1_release.py")
G1_NAMES = ("eval/compare.py", "eval/tests/test_compare.py")  # a tree that names one of them is read by amendment 3
AMEND3_FILE = "runs/referee/place-v1-section6/amendment3-r7.json"
R7_AMENDMENT_3 = (
    "R7 AMENDMENT 3 (pcb-sy38 step 2, 2026-10-13; the Referee's rulings runs/referee/pcb-sy38/ruling-r7.md point 5 "
    "and ruling-step2.md sections 5 and 7, its content named before release g1's commit existed; made with no row "
    "read anew). Since release g1 (4507179, the corrected promote comparison) eval/ may differ from e7's release "
    "commit fdd5eef also in eval/compare.py and eval/tests/test_compare.py. A tree in which `git diff --name-only "
    "fdd5eef <tree> -- eval` names either of the two is read so: all four files of release g1 (those two, "
    "eval/PROTOCOL.md and eval/tests/test_p1_release.py) must have the blob ids they have at 4507179, read from "
    "git; every other path named must be in R7's list or be one of the first amendment's two files, those with "
    "d12108c's blob ids as before. In such a tree the first amendment's check that the loaded files have fdd5eef's "
    "blob ids IN THE TREE no longer decides for eval/compare.py, which is one of g1's four and is held to 4507179's "
    "id instead (the check's reading stays in the tree block as information); for eval/__init__.py it decides as "
    "before. Why that is safe: since amendment 2 the comparison's bytes come from fdd5eef through git and are "
    "checked by blob id, so the tree's copy of eval/compare.py says nothing about what was computed. A tree that "
    "names neither of the two is read exactly as before, that check included. A blob id git does not give counts as "
    "wrong. The comparison this tool computes with stays e7's (amendment 2): reading place-v1 under g1's comparison "
    "is a separate task with its own tool and report. R7's text, its hash, the first two amendments, R1 to R6 and "
    "every word and number of the reading are untouched: the report must come out the same but for its tree block.")
HEX = re.compile(r"^[0-9a-f]{40}$")
PIN_KEYS = ("name", "commit", "eval_commit", "budget_s", "seed")
RULES = [
    "R1 SIDES. Champion B = grid packing: the rows of its 3 A/A runs under e7 (grid-place-v1-p1-aa1-e7, -aa2-e7, "
    "-aa3-e7) as 3 seeds a board. They are the runs of the published bar (scoreboard/baselines/grid-e7-place-v1.json; "
    "eval/PROTOCOL.md section 11: the bar comes from 3 A/A runs). Candidate A = every stored e7 run of the version as "
    "seeds: placement-v4 its 3 runs (3 rows a board); joint-search-v2 its first run and the re-run of 8 boards (2 rows "
    "on those 8, 1 row on the other 26). The text: eval/compare.py takes per-(board, seed) rows and averages a "
    "board's seeds before anything else; section 6 condition 4 reads 'clean on every seed' for B and 'not clean' for "
    "A, which decide() reads as A's clean share below 1.",
    "R2 SECOND READING, fixed now and labelled 'first run alone': A = the version's first run only "
    "(placement-v4-place-v1-p1-e7; joint-search-v2-place-v1-p1-e7), B as in R1. It never replaces R1's word; the "
    "report says whether it differs.",
    "R3 ROLE. decide() promotes on the role 'dev' only, and no code names a role for a placement suite. The word of "
    "this task ('as far as the suite's own comparison goes') is decide() with the role dev. Beside it the report "
    "gives decide() with a guard role: that is place-v1's role since the human's letter B and the place-v2 release "
    "(comms/rfc/2026-10-11-second-placement-suite.md part (iii): place-v2 decides promotion, place-v1 guards), and "
    "there the best possible word is INCONCLUSIVE (promotion needs the dev suite).",
    "R4 P0 FIRST. A void row (P0_ok false) must carry T0 false, T2 = 0, clean false and the flag P0, so that decide() "
    "reads it as a T0 failure with T2 0; a row that breaks this stops the tool.",
    "R5 CONDITION 5 through an adapter (place_suite's meta.json has none of decide()'s six names): evaluator = the "
    "rows' evaluator; suite and suite_sha256 = the meta key's suite and manifest_sha256; budget = the pin (name, "
    "commit, eval_commit, budget_s, seed) and placer_cap_s; kicad_version = the versions in the routed rows' detail; "
    "hardware = the number of pinned CPUs and the jobs of the run (the runner stores no machine name: a gap, named in "
    "the report). Runs of one side that differ among themselves in these fields stop the tool. Every row must say "
    "scorer p1 and carry the pin.",
    "R6 REGRESSION LIST. None exists for place-v1 (no earlier champion): condition 4 reads this suite only.",
    "R7 WHAT COUNTS. Each rows.jsonl must be the composed e7 file (sha256 in "
    "runs/referee/e7-step3/place-composed-record.json; the grid's also in the bar file), and eval/ may differ from "
    "e7's release commit fdd5eef only in the release list and the five files of the place-v2 release, so "
    "eval/compare.py has the release's bytes. This is a gate reading, not a promote decision: a promotion also needs "
    "the hidden test's not-worse and, since letter B, rows on place-v2.",
]
RELEASE_WOULD_ADD = [
    "place_suite's meta.json under decide()'s names: candidate, evaluator, suite, suite_sha256, budget, hardware (as "
    "run_suite.hardware()), kicad_version, suite_role, and the scoring tree's commit (section 11's Limits already "
    "names the missing commit)",
    "a role for each placement suite in eval/ (place-v2 dev, place-v1 guard), as run_suite.SUITE_ROLES has for the "
    "routing suites; today the roles stand only in the accepted request's part (iii)",
    "a summary file that `python3 -m eval.compare A B` can read (it wants 'rows' and 'meta'; place_suite's "
    "summary.json has neither in that shape)",
    "P0 as its own column of the per-board comparison (section 11: 'comparisons put P0 first'); decide() sees a P0 "
    "failure only as the void row's T0 failure",
]
LIMITS = [
    "The rows are stored rows scored again under e7 (composed runs); nothing was routed for this report.",
    "Hardware in condition 5 is the pinned CPU count and jobs only; load at run time is in each row but not compared.",
    "A candidate with 3 runs is held to 'clean in every run' on the champion's always-clean boards, a candidate with "
    "1 run to that one run: the two candidates are not held to the same number of seeds (R1).",
    "No place-v2 row exists yet, so no promote decision can be taken for a placement or search version today.",
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def rules_sha() -> str:
    return sha("\n".join(RULES).encode())


def r6(x):
    return None if x is None else round(x, 6)


def tool(name: str):
    spec = importlib.util.spec_from_file_location(f"_{name}_for_decide_place", Path(__file__).with_name(f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def amendment_sha() -> str:
    return sha(R7_AMENDMENT.encode())


def amendment3_sha() -> str:
    return sha(R7_AMENDMENT_3.encode())


def tree_decide(names, at_tree: dict, at_h2: dict, loaded_tree: dict, loaded_release: dict,
                g1_tree: dict | None = None, g1_release: dict | None = None) -> dict:
    """R7 with its amendments, on read or made-up inputs. names = eval/ paths git names as different from fdd5eef;
    at_tree / at_h2 = blob id of each h2 file in the tree and at d12108c; loaded_tree / loaded_release = blob id of
    each LOADED_EVAL file in the tree and at fdd5eef; g1_tree / g1_release = blob id of each G1_EVAL_FILES file in the
    tree and at 4507179 (amendment 3: read only when names holds one of G1_NAMES). A blob id git did not give counts
    as wrong. A tree that names none of G1_NAMES gets the keys and values it got before amendment 3."""
    names = sorted(set(names))
    g1 = any(n in G1_NAMES for n in names)
    outside = [n for n in names if n not in ALLOWED_EVAL_DIFF and n not in H2_EVAL_DIFF
               and not (g1 and n in G1_NAMES)]
    named = [n for n in names if n in H2_EVAL_DIFF]
    wrong = [n for n in named if not HEX.match(str(at_tree.get(n) or "")) or at_tree.get(n) != at_h2.get(n)]
    moved = [n for n in LOADED_EVAL
             if not HEX.match(str(loaded_tree.get(n) or "")) or loaded_tree.get(n) != loaded_release.get(n)]
    d = {"eval_differs_from_release_only_in": names, "ok": not outside and not wrong and not moved,
         "outside_r7_and_amendment": outside, "h2_files_named": named, "h2_files_not_at_d12108c": wrong,
         "loaded_eval_files_not_at_release": moved,
         "loaded_eval_blobs": {n: loaded_tree.get(n) or None for n in LOADED_EVAL}}
    if g1:  # amendment 3: g1's four files by blob id; eval/compare.py's in-tree check is information there
        g1_tree, g1_release = g1_tree or {}, g1_release or {}
        g1_wrong = [n for n in G1_EVAL_FILES
                    if not HEX.match(str(g1_tree.get(n) or "")) or g1_tree.get(n) != g1_release.get(n)]
        decides = [n for n in LOADED_EVAL if n not in G1_EVAL_FILES]
        d.update({"ok": not outside and not wrong and not g1_wrong and not [n for n in moved if n in decides],
                  "g1_files_named": [n for n in names if n in G1_EVAL_FILES], "g1_files_not_at_4507179": g1_wrong,
                  "in_tree_check_decides_for": decides})
    return d


def tree_read(root: Path = ROOT, rev: str | None = None) -> dict:
    """tree_decide on root's working files (rev None: the bytes python imports) or on a commit of this repository.
    A git failure on the diff never reads as a pass."""
    def git(*a):
        r = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True)
        return r.returncode, r.stdout.strip()

    def blob(path: str, at: str | None) -> str:
        rc, out = git("hash-object", path) if at is None else git("rev-parse", f"{at}:{path}")
        return out if rc == 0 else ""
    rc, out = git("diff", "--name-only", RELEASE_COMMIT, *([rev] if rev else []), "--", "eval")
    d = tree_decide(out.split(), {n: blob(n, rev) for n in H2_EVAL_DIFF}, {n: blob(n, H2_COMMIT) for n in H2_EVAL_DIFF},
                    {n: blob(n, rev) for n in LOADED_EVAL}, {n: blob(n, RELEASE_COMMIT) for n in LOADED_EVAL},
                    {n: blob(n, rev) for n in G1_EVAL_FILES}, {n: blob(n, G1_COMMIT) for n in G1_EVAL_FILES})
    if rc != 0:
        d.update({"ok": False, "git_diff_failed": True})
    return d


def tree_check(problems: list, root: Path = ROOT) -> dict:
    """eval/ against e7's release commit by R7 and its amendment (so the loaded eval files are the release's)."""
    d = tree_read(root)
    if not d["ok"]:
        why = {k: d[k] for k in ("outside_r7_and_amendment", "h2_files_not_at_d12108c",
                                 "loaded_eval_files_not_at_release", "g1_files_not_at_4507179", "git_diff_failed")
               if d.get(k)}
        problems.append(f"eval/ differs from {RELEASE_COMMIT} outside the allowed files: {json.dumps(why)[:200]}")
    if d["h2_files_named"]:  # the amendment carries this reading: its text must be the fixed one
        af = root / AMEND_FILE
        fixed = json.loads(af.read_text()) if af.exists() else {}
        if fixed.get("sha256") != amendment_sha():
            problems.append(f"the R7 amendment is not fixed: run `{ME} amend` first")
        d["r7_amendment"] = {"sha256": amendment_sha(), "written": fixed.get("written"), "file": AMEND_FILE}
    if d.get("g1_files_named"):  # amendment 3 carries this reading: its text must be the fixed one
        af = root / AMEND3_FILE
        fixed = json.loads(af.read_text()) if af.exists() else {}
        if fixed.get("sha256") != amendment3_sha():
            problems.append(f"the R7 amendment 3 is not fixed: run `{ME} amend3` first")
        d["r7_amendment_3"] = {"sha256": amendment3_sha(), "written": fixed.get("written"), "file": AMEND3_FILE}
    return d


def amendment2_sha() -> str:
    return sha(R7_AMENDMENT_2.encode())


def comparison(problems: list, root: Path = ROOT):
    """R7 amendment 2: e7's comparison from fdd5eef's blob, read from git, whatever the tree's eval/ holds. The
    amendment carries every reading, so its text must be the fixed one (root = where its hash file lies)."""
    af = root / AMEND2_FILE
    fixed = json.loads(af.read_text()) if af.exists() else {}
    if fixed.get("sha256") != amendment2_sha():
        problems.append(f"the R7 amendment 2 is not fixed: run `{ME} amend2` first")
    src = tool("e7_compare")
    if src.BLOB not in R7_AMENDMENT_2 or src.RELEASE_COMMIT != RELEASE_COMMIT:
        problems.append("scoreboard/tools/e7_compare.py does not pin the blob the R7 amendment 2 names")
        return None, {}
    try:
        mod = src.load(ROOT)
    except RuntimeError as e:
        problems.append(f"e7's comparison cannot be taken from {RELEASE_COMMIT}: {e}")
        return None, {}
    return mod, {"from": f"{src.RELEASE_COMMIT}:{src.PATH}", "blob": src.BLOB, "read_by": "scoreboard/tools/e7_compare.py",
                 "r7_amendment_2": {"sha256": amendment2_sha(), "written": fixed.get("written"), "file": AMEND2_FILE}}


def load_run(run: str, root: Path = ROOT):
    d = root / "runs/eval" / run / SUITE
    raw = (d / "rows.jsonl").read_bytes()
    return [json.loads(x) for x in raw.decode().splitlines() if x.strip()], json.loads((d / "meta.json").read_text()), sha(raw)


def void_problems(run: str, rows: list) -> list:
    """Rule R4: a P0 failure must be a row decide() reads as void, and no other row may carry the flag P0."""
    out = []
    for r in rows:
        t = r.get("tiers") or {}
        flagged = "P0" in (t.get("flags") or [])
        if not r.get("P0_ok"):
            if (t.get("T0_integrity_ok") is not False or t.get("T2_legal_completion") != 0.0 or t.get("clean_pass")
                    or not flagged):
                out.append(f"{run}: {r.get('board')}: a P0 failure that decide() would not read as void")
        elif flagged:
            out.append(f"{run}: {r.get('board')}: flag P0 on a row whose P0 passed")
    return out


def run_fields(rows: list, meta: dict, problems: list, run: str) -> dict:
    """Rule R5: decide()'s six condition-5 names from what place_suite stored for one run."""
    key = meta.get("key") or {}
    pin = {k: (key.get("inner_router") or {}).get(k) for k in PIN_KEYS}
    ev = sorted({str(r.get("evaluator")) for r in rows} | {str((r.get("tiers") or {}).get("evaluator")) for r in rows})
    not_p1 = [r.get("board") for r in rows if r.get("scorer") != "p1"]
    not_pin = [r.get("board") for r in rows if {k: (r.get("inner_router") or {}).get(k) for k in PIN_KEYS} != pin]
    kv = sorted({((r.get("tiers") or {}).get("detail") or {}).get("kicad_version") for r in rows} - {None})
    if len(ev) != 1 or not_p1 or not_pin:
        problems.append(f"{run}: evaluator {ev}, rows not p1 {not_p1[:3]}, rows without the pin {not_pin[:3]}")
    return {"evaluator": ev[0] if len(ev) == 1 else ev, "suite": key.get("suite"),
            "suite_sha256": key.get("manifest_sha256"),
            "budget": {"inner_router": pin, "placer_cap_s": key.get("placer_cap_s")},
            "hardware": {"pinned_cpus": len(meta.get("cpus") or []), "jobs": meta.get("jobs")},
            "kicad_version": kv[0] if len(kv) == 1 else kv}


def side_meta(name: str, fields: list, problems: list) -> dict:
    if any(f != fields[0] for f in fields):
        problems.append(f"{name}: its runs differ among themselves in the fields of condition 5")
    return {"candidate": name, **fields[0]}


def tier_rows(rows: list) -> list:
    return [{"board": r["board"], "tiers": r["tiers"]} for r in rows]


def reading(compare, a_rows: list, b_rows: list, meta_a: dict, meta_b: dict) -> dict:
    """decide() once with the role dev (the task's word) and once as a guard (rule R3), with each condition's numbers."""
    dev = compare.decide(a_rows, b_rows, meta_a, meta_b, "dev")
    guard = compare.decide(a_rows, b_rows, meta_a, meta_b, "guard")
    va = {k: compare.board_value(v) for k, v in compare.group_rows(a_rows).items()}
    vb = {k: compare.board_value(v) for k, v in compare.group_rows(b_rows).items()}
    boot = {k: {x: (r6(y) if x != "n" else y) for x, y in v.items()} for k, v in dev["bootstrap"].items()}
    agg = lambda rows: {k: r6(v) if isinstance(v, float) else v for k, v in compare.aggregate(rows).items()}  # noqa: E731
    return {
        "word": dev["decision"].upper(), "reason": dev["reason"],
        "word_as_guard": guard["decision"].upper(), "reason_as_guard": guard["reason"],
        "conditions": dev["conditions"],
        "numbers": {
            "1": {"A_boards_with_T0_false_or_T1_not_0": sorted(k for k in va if not (va[k]["T0"] and va[k]["T1"] == 0))},
            "2": {"T2_lower_bound": boot["T2"]["lo"], "clean_pass_lower_bound": boot["clean_pass"]["lo"],
                  "needs_at_least": -compare.GATE_EPS},
            "3": {"T2": boot["T2"], "clean_pass": boot["clean_pass"], "T3": boot["T3"],
                  "dominates_t0_t3": dev["dominates_t0_t3"], "wins": dev["wins"], "losses": dev["losses"],
                  "ties": dev["ties"], "per_tier": dev["per_tier"]},
            "4": {"B_clean_on_every_seed": sorted(k for k in vb if vb[k]["clean"] == 1.0),
                  "rows_of_A_on_them": {k: va[k]["seeds"] for k in sorted(vb) if vb[k]["clean"] == 1.0 and k in va},
                  "of_them_not_clean_for_A": dev["regressed_boards"]},
            "5": {"mismatch": dev["mismatch"]},
        },
        "seeds_of_A_per_board": sorted({v["seeds"] for v in va.values()}),
        "aggregate_A": agg(a_rows), "aggregate_B": agg(b_rows),
        "per_board": [{k: (r6(v) if isinstance(v, float) else v) for k, v in p.items()} for p in dev["per_board"]],
    }


def cond4_detail(boards: list, runs: list, loaded: dict) -> list:
    out = []
    for b in boards:
        per = []
        for run in runs:
            for r in loaded[run][0]:
                if r["board"] == b:
                    t = r["tiers"]
                    per.append({"run": run, "P0_ok": r.get("P0_ok"), "clean": bool(t.get("clean_pass")),
                                "T2": r6(t.get("T2_legal_completion")), "T3": t.get("T3_drc_errors"),
                                "t3_kinds": r.get("t3_kinds")})
        out.append({"board": b, "A_rows": per})
    return out


def build(root: Path = ROOT):
    problems: list = []
    rf = root / RULES_FILE
    fixed = json.loads(rf.read_text()) if rf.exists() else {}
    if fixed.get("sha256") != rules_sha():
        return None, [f"the rules are not fixed: run `{ME} rules` first (no row is read before that)"]
    tree = tree_check(problems, root)
    compare, tree["comparison"] = comparison(problems, root)  # R7 amendment 2: e7's from git, never the tree's
    if compare is None:
        return None, problems

    every = CHAMPION["runs"] + [r for c in CANDIDATES.values() for r in c["runs"]]
    try:
        loaded = {r: load_run(r, root) for r in every}
        ids = sorted(json.loads((root / SUITE_FILE).read_text())["ids"])
        bar = json.loads((root / BAR).read_text())
    except (OSError, ValueError, KeyError) as e:
        return None, problems + [f"cannot read the stored rows: {e}"]
    tool("place_e7").record(every, problems, root)
    if [(x["id"], x["rows_sha256"]) for x in bar["runs"]] != [(r, loaded[r][2]) for r in CHAMPION["runs"]]:
        problems.append("the champion's runs are not the bar file's runs (ids or rows sha256)")
    fields = {}
    for run, (rows, meta, _) in loaded.items():
        problems += void_problems(run, rows)
        fields[run] = run_fields(rows, meta, problems, run)
        got = sorted(r["board"] for r in rows)
        whole = run in CHAMPION["runs"] or any(run == c["first"] or len(c["runs"]) == 3 for c in CANDIDATES.values()
                                                 if run in c["runs"])
        if (whole and got != ids) or len(set(got)) != len(got) or not set(got) <= set(ids):
            problems.append(f"{run}: its boards are not the suite's ({len(got)} rows)")
    meta_b = side_meta(CHAMPION["name"], [fields[r] for r in CHAMPION["runs"]], problems)
    b_rows = [x for r in CHAMPION["runs"] for x in tier_rows(loaded[r][0])]
    cands = {}
    for name, c in CANDIDATES.items():
        meta_a = side_meta(name, [fields[r] for r in c["runs"]], problems)
        if problems:
            continue
        main = reading(compare, [x for r in c["runs"] for x in tier_rows(loaded[r][0])], b_rows, meta_a, meta_b)
        first = reading(compare, tier_rows(loaded[c["first"]][0]), b_rows, meta_a, meta_b)
        cands[name] = {
            "word": main["word"], "reason": main["reason"], "word_as_guard": main["word_as_guard"],
            "reason_as_guard": main["reason_as_guard"], "runs": c["runs"], "rows": sum(len(loaded[r][0]) for r in c["runs"]),
            "condition_5_fields": {k: v for k, v in meta_a.items() if k != "candidate"},
            "condition_4_boards": cond4_detail(main["numbers"]["4"]["of_them_not_clean_for_A"], c["runs"], loaded),
            "all_runs_as_seeds": main,
            "first_run_alone": {k: first[k] for k in ("word", "reason", "word_as_guard", "conditions", "numbers",
                                                      "aggregate_A")},
            "first_run_alone_differs": first["word"] != main["word"] or first["conditions"] != main["conditions"],
        }
    if problems:
        return None, problems
    rep = {
        "task": TASK, "date": "2026-10-11", "kind": "section 6 gate reading from stored rows (no run, no promote "
        "decision, no hidden-test call)", "suite": SUITE, "release": RELEASE, "scorer": "p1",
        "release_commit": RELEASE_COMMIT, "generated_by": ME,
        "path": {"decide_reads_the_stored_rows": True, "decide_reads_the_stored_meta": False,
                 "role_named_in_code": False, "word": "PATH-WITH-ADAPTER",
                 "note": "eval.compare.decide() is called on the stored rows; the condition-5 fields and the role come "
                         "from the adapter (rules R3 and R5). Conditions 1 to 4 and the words are decide()'s own."},
        "rules": RULES, "rules_sha256": rules_sha(), "rules_fixed": fixed.get("written"),
        "champion": {"name": CHAMPION["name"], "runs": CHAMPION["runs"], "rows": len(b_rows), "bar": BAR,
                     "condition_5_fields": {k: v for k, v in meta_b.items() if k != "candidate"}},
        "candidates": cands, "params": {"GATE_EPS": compare.GATE_EPS, "T2_TOL": compare.T2_TOL,
                                        "N_BOOT": compare.N_BOOT, "SEED": compare.SEED, "CONF": compare.CONF},
        "tree": tree, "release_would_add": RELEASE_WOULD_ADD, "limits": LIMITS,
        "champions_json": "unchanged (no promote decision here)", "hidden_test": "not called",
    }
    return rep, []


def _iv(b: dict) -> str:
    return "n 0" if not b["n"] else f"{b['mean']:+.6f} [{b['lo']:+.6f}, {b['hi']:+.6f}]"


def render(rep: dict) -> str:
    L = ["# place-v1 under e7: the section 6 gate for placement-v4 and joint-search-v2 against grid packing", "",
         f"Task {rep['task']}, {rep['date']}. {rep['kind']}. Generated by {rep['generated_by']}; every number is in",
         f"the .json beside this file. Scorer p1, evaluator e7 (release commit {rep['release_commit']}).", "",
         "## Rules (fixed before any row was read for a decision; "
         f"sha256 {rep['rules_sha256'][:16]}, written {rep['rules_fixed']})", ""]
    L += [f"- {r}" for r in rep["rules"]]
    L += ["", "<!-- results below -->", "## The path", "",
          f"{rep['path']['word']}: {rep['path']['note']} The stored meta.json has none of decide()'s six condition-5",
          "names, so decide() on it alone would pass condition 5 with nothing compared.", "", "## Result", "",
          "| candidate | word (role dev) | word as a guard | 1 | 2 | 3 | 4 | 5 | first run alone |",
          "|---|---|---|---|---|---|---|---|---|"]
    yn = lambda b: "holds" if b else "FAILS"  # noqa: E731
    for name, c in rep["candidates"].items():
        k = c["all_runs_as_seeds"]["conditions"]
        L.append(f"| {name} | {c['word']} | {c['word_as_guard']} | " + " | ".join(yn(k[x]) for x in k)
                 + f" | {c['first_run_alone']['word']}" + (" (differs)" if c["first_run_alone_differs"] else "") + " |")
    for name, c in rep["candidates"].items():
        m, n = c["all_runs_as_seeds"], c["all_runs_as_seeds"]["numbers"]
        a, b = m["aggregate_A"], m["aggregate_B"]
        L += ["", f"### {name}: {c['word']} ({c['reason']})", "",
              f"- Rows: {c['rows']} from {', '.join(c['runs'])}; seeds a board {m['seeds_of_A_per_board']}. Mean T2 "
              f"{a['mean_T2']} against {b['mean_T2']}, clean share {a['clean_pass_rate']} against "
              f"{b['clean_pass_rate']}, T0 failures {a['T0_failures']} against {b['T0_failures']} boards.",
              f"- 1 (T0 true and T1 = 0 on every board): boards failing {n['1']['A_boards_with_T0_false_or_T1_not_0'] or 'none'}.",
              f"- 2 (lower bounds at least {n['2']['needs_at_least']}): T2 {n['2']['T2_lower_bound']}, clean share "
              f"{n['2']['clean_pass_lower_bound']}.",
              f"- 3: T2 {_iv(n['3']['T2'])}; clean share {_iv(n['3']['clean_pass'])}; T3 {_iv(n['3']['T3'])} over "
              f"{n['3']['T3']['n']} boards; wins {n['3']['wins']}, losses {n['3']['losses']}, ties {n['3']['ties']} "
              f"(by tier {json.dumps(n['3']['per_tier'])}); loses none and wins one on T0..T3: {n['3']['dominates_t0_t3']}.",
              f"- 4: the champion is clean on every seed on {len(n['4']['B_clean_on_every_seed'])} boards; not clean "
              f"for the candidate: {n['4']['of_them_not_clean_for_A'] or 'none'}. Rows of the candidate on those "
              "boards: " + ", ".join(f"{s} on {sum(1 for v in n['4']['rows_of_A_on_them'].values() if v == s)}"
                                     for s in sorted(set(n['4']['rows_of_A_on_them'].values()))) + "."]
        for d in c["condition_4_boards"]:
            L.append(f"  - {d['board']}: " + "; ".join(
                f"{x['run']}: clean {x['clean']}, T2 {x['T2']}, T3 {x['T3']} {json.dumps(x['t3_kinds'])}" for x in d["A_rows"]))
        f = c["first_run_alone"]
        L += [f"- 5: fields that differ {n['5']['mismatch'] or 'none'} (evaluator, suite, suite sha256, budget, hardware, "
              "KiCad version through the adapter).",
              f"- As a guard (place-v1's role since the place-v2 release): {c['word_as_guard']} ({c['reason_as_guard']}).",
              f"- First run alone: {f['word']}; conditions {json.dumps(f['conditions'])}; not clean on the champion's "
              f"always-clean boards: {f['numbers']['4']['of_them_not_clean_for_A'] or 'none'}."]
    L += ["", "## What a release would have to add for a promote decision of a placement version", ""]
    L += [f"- {x}" for x in rep["release_would_add"]]
    L += ["", "## Limits", ""] + [f"- {x}" for x in rep["limits"]]
    L += ["", f"scoreboard/champions.json: {rep['champions_json']}. Hidden test: {rep['hidden_test']}.", ""]
    return "\n".join(L)


def main(argv: list) -> int:
    if argv[:1] == ["rules"]:
        p = ROOT / RULES_FILE
        if p.exists():
            same = json.loads(p.read_text()).get("sha256") == rules_sha()
            print(json.dumps({"rules": "already written", "same_text": same}))
            return 0 if same else 2
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"sha256": rules_sha(), "written": time.strftime("%Y-%m-%d %H:%M:%S"),
                                 "rules": RULES}, indent=1) + "\n")
        print(json.dumps({"rules": "written", "sha256": rules_sha()[:16], "file": RULES_FILE}))
        return 0
    if argv[:1] == ["amend3"]:  # the hash of the R7 amendment 3 (pcb-sy38 step 2), written once; reads no row
        p = ROOT / AMEND3_FILE
        if p.exists():
            same = json.loads(p.read_text()).get("sha256") == amendment3_sha()
            print(json.dumps({"amendment_3": "already written", "same_text": same}))
            return 0 if same else 2
        p.write_text(json.dumps({"sha256": amendment3_sha(), "written": time.strftime("%Y-%m-%d %H:%M:%S"),
                                 "amends": "R7", "rules_sha256": rules_sha(), "first_amendment_sha256": amendment_sha(),
                                 "amendment_2_sha256": amendment2_sha(), "text": R7_AMENDMENT_3}, indent=1) + "\n")
        print(json.dumps({"amendment_3": "written", "sha256": amendment3_sha()[:16], "file": AMEND3_FILE}))
        return 0
    if argv[:1] == ["amend2"]:  # the hash of the R7 amendment 2 (pcb-sy38), written once; reads no row
        p = ROOT / AMEND2_FILE
        if p.exists():
            same = json.loads(p.read_text()).get("sha256") == amendment2_sha()
            print(json.dumps({"amendment_2": "already written", "same_text": same}))
            return 0 if same else 2
        p.write_text(json.dumps({"sha256": amendment2_sha(), "written": time.strftime("%Y-%m-%d %H:%M:%S"),
                                 "amends": "R7", "rules_sha256": rules_sha(), "first_amendment_sha256": amendment_sha(),
                                 "text": R7_AMENDMENT_2}, indent=1) + "\n")
        print(json.dumps({"amendment_2": "written", "sha256": amendment2_sha()[:16], "file": AMEND2_FILE}))
        return 0
    if argv[:1] == ["amend"]:  # the R7 amendment's hash, written once; reads no row
        p = ROOT / AMEND_FILE
        if p.exists():
            same = json.loads(p.read_text()).get("sha256") == amendment_sha()
            print(json.dumps({"amendment": "already written", "same_text": same}))
            return 0 if same else 2
        p.write_text(json.dumps({"sha256": amendment_sha(), "written": time.strftime("%Y-%m-%d %H:%M:%S"),
                                 "amends": "R7", "rules_sha256": rules_sha(), "text": R7_AMENDMENT}, indent=1) + "\n")
        print(json.dumps({"amendment": "written", "sha256": amendment_sha()[:16], "file": AMEND_FILE}))
        return 0
    rep, problems = build()
    if problems:
        print(json.dumps({"stop": problems[:8]}))
        return 2
    pub, new = ROOT / f"{STEM}.json", json.loads(json.dumps(rep))
    old = json.loads(pub.read_text()) if pub.exists() else None
    against = {"published_exists": old is not None,
               "same_as_published_but_tree": old is not None and {k: v for k, v in new.items() if k != "tree"}
               == {k: v for k, v in old.items() if k != "tree"},
               "tree_block_moved": old is not None and new["tree"] != old.get("tree")}
    if "--check" not in argv:
        (ROOT / f"{STEM}.json").write_text(json.dumps(rep, indent=1) + "\n")
        (ROOT / f"{STEM}.md").write_text(render(rep))
    print(json.dumps({"path": rep["path"]["word"], "written": "--check" not in argv, **against, **{
        n: {"word": c["word"], "as_guard": c["word_as_guard"], "conditions": c["all_runs_as_seeds"]["conditions"],
            "cond4_boards": c["all_runs_as_seeds"]["numbers"]["4"]["of_them_not_clean_for_A"],
            "first_run_alone": c["first_run_alone"]["word"]} for n, c in rep["candidates"].items()}}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
