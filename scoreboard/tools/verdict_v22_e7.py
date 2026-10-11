#!/usr/bin/env python3
"""The verdict on fr-keepout@v22 (router 5a50705) under e7 against the e7 bar of fr-keepout@v21 (pcb-fq8p).

Routes nothing and scores nothing: it reads stored rows. Steps, in this order; each refuses to run before the one
before it left its file under runs/referee/fr-keepout-v22-e7/:
  rules    appends READING_RULES to the report draft (once) and writes rules-hash.json (sha256 of the bead's two
           rule texts in the draft and of READING_RULES, time from the clock). Opens no candidate row.
  falls    rule 3's fall list from FIRST rows only (no second row is opened); written once to falls.json.
  verdict  first rows + second rows -> line_gain and rule A; writes verdict-summary.json and verdict-boards.json.
  report   recomputes, stops unless the summary equals the stored one, writes the report (json + md) and the
           evaluated.txt line. READING (the bottom of this file) is the only text written after the numbers.
--check runs every check and computation of the named step, writes nothing and prints no score.
The arithmetic (board entries, Gain rules, never items, decide) is scoreboard/tools/verdict_rerun.py's, imported;
READING_RULES says how it is applied here and wins over that file's docstring.

Usage: uv run python scoreboard/tools/verdict_v22_e7.py rules|falls|verdict|report [--check]
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import bar_pairing as BP  # noqa: E402
import verdict_rerun as VR  # noqa: E402

ME = "scoreboard/tools/verdict_v22_e7.py"
RELEASE, RELEASE_COMMIT, ALLOWED_EVAL_DIFF = "e7", "fdd5eef", {"eval/RELEASES"}
TASK, LINE, CAND, SHORT, ROUTER_COMMIT, CHAMPION = "pcb-fq8p", "fr-keepout", "fr-keepout@v22", "v22", "5a50705", "fr-keepout@v21"
VS = "fr-keepout@v21 (e7 bar: per board the mean of its 3 composed e7 runs)"
FIRST, RR, FALL, STORED, FRESH_RUN = ("fr-keepout@v22-e7-c1", "fr-keepout@v22-e7-rr", "fr-keepout@v22-e7-fall",
                                      "fr-keepout@v22-e6", "fr-keepout@v22-e7-fresh")
V21_STORED = "fr-keepout@v21-e6-aa1"
SUITES = [{"sv": "dev-v2", "folder": "dev-v2", "rows": 56, "decides": True},
          {"sv": "dev-v1", "folder": "dev", "rows": 97, "decides": False}]
SIX = ["pcbench__cat-trainer_teensy_base_pcb", "pcbench__4_digit_hex_display_4_digit_display",
       "pcbench__NRC2016_usb_sio", "pcbench__srambo_1_srambo_1", "pcbench__kitspace_dropbot-front-panel",
       "pcbench__kitspace_120-channel-test-board"]
FRESH = ["pcbench__prog-cc-100mA_prog-cc-100mA", "pcbench__badge2016_Badge_init"]
WITNESS = {b: 210.0 for b in SIX} | {"pcbench__kitspace_120-channel-test-board": 264.0}
MAX_FALL = 3
SCR = ROOT / "runs/referee/fr-keepout-v22-e7"
DRAFT = ROOT / "scoreboard/reports/2026-10-11-fr-keepout-v22-e7-draft.md"
STEM = ROOT / "scoreboard/reports/2026-10-11-fr-keepout-v22-e7"
EVALUATED, EVALUATED_LINE = ROOT / "scoreboard/evaluated.txt", f"{CAND} {ROUTER_COMMIT}"
CYCLE, TODAY = "20261011-152454-c1", "2026-10-11"
RULES_MARK = "## Reading rules under e7"
EPS = BP.EPS

READING_RULES = """## Reading rules under e7 (Referee, written before any v22 tier was read)

The bead's RULE above and the e7 spec in its note of PLAN c20261011-094536 (items 1 to 3) win over this text.
R1. Rows. dev-v2: the first row of each of the 56 boards is its row in runs/eval/fr-keepout@v22-e7-c1/dev-v2 (54
    stored rows scored again under e7 + 2 fresh rows). The second row of the six treated boards is their row in
    runs/eval/fr-keepout@v22-e7-rr/dev-v2. dev-v1: one row per board, runs/eval/fr-keepout@v22-e7-c1/dev (97).
    Bar: per board the mean of v21's 3 composed e7 runs (scoreboard/baselines/fr-keepout-v21-e7-<suite>.json).
    Floors: scoreboard/noise/e7-<suite>.json.
R2. A row's values are eval.compare.board_value of that one row (release e7); T2 of an error row is 0. A board's
    T2 is the mean of its rows: two for the six and for a re-run fall board, one for every other board.
R3. threshold(board) = max(0.03, 3 x the board's spread in the bar file).
R4. Fall list (rule 3's re-run), from first rows only, before any second row is opened (step `falls`): every
    dev-v2 board outside the six whose first-row T2 is below its bar T2 by more than its threshold. Each is routed
    once (the fresh job's one-board command, in the foreground, one at a time, beside no other routing). More than
    3: stop, bead note, no verdict. The two boards whose first row is itself a fresh e7 row (prog-cc-100mA,
    badge2016) are re-run like any other board if they fall: program.md's "a board that falls further is re-run
    once" has no exception, and I read the note's "has no fresh e7 row" as naming the six, whose re-run exists.
    The six are never on the list: their second row exists whatever the first row is. No dev-v1 board is re-run.
R5. A board with two rows: rise = both rows above the bar by more than the threshold; fall = both rows below it by
    more than the threshold; up by 0.10 = both rows at bar + 0.10 or more; became clean = v21 clean in 0 of its 3
    runs and v22 clean in both rows; became unclean = v21 clean in 3 of 3 and v22 clean in neither row.
R6. A board with one row (untreated, not on the fall list) cannot count as up by 0.10, as a rise or as became
    clean: each needs the re-run's confirmation and the fixed re-run set gives none. If its one row is not clean
    where v21 was clean in all 3 runs it is listed as "not clean in its one row" and it BLOCKS rule 2 (the
    stricter reading: "none becomes unclean" cannot be confirmed away without a re-run the rule does not allow).
R7. Gain rules on dev-v2's 56 real boards:
    rule 1: mean T2 - bar mean >= max(real noise floor, min(0.01, (1 - bar mean) / 4));
    rule 2: 2 or more boards became clean (R5), none became unclean (R5), none blocks (R6);
    rule 3: a board up by 0.10 in both rows (R5) and no board with a fall (R5).
    Never a gain: a board of either suite whose bar has no T0 failure (no short) in any run and whose v22 row,
    any of them, has a T0 failure (a short); or dev-v1's synthetic mean T2 below the bar's by more than the
    synthetic floor. line_gain = yes if a rule holds and no never item does, else no.
    The same arithmetic on dev-v1's 7 real boards is printed as information (one row each, so R6 applies).
R8. Rule A: eval.compare.decide as released, per suite. A = every v22 row of the suite (first and second rows),
    B = the rows of v21's 3 composed runs named in scoreboard/champions.json (sha256 checked, cross-checked
    against the bar file), role from the run meta (dev-v2 "dev", dev-v1 "guard"). Overall: "promote, pending
    hidden test" only if dev-v2 says promote and dev-v1 does not say reject; otherwise dev-v2's decision (or
    "no promote: guard suite rejects"). No hidden-test call follows from this task either way.
R9. An evaluator error row counts as the board rule counts it (T0 failure, T2 = 0). If one exists, both verdicts
    are also printed without the error boards: arithmetic only, not a verdict.
R10. Load window. The stored first run was routed 06:04 to 07:34 beside other work from 06:46 to 07:26 (bead
    notes). The window boards come from file times only (scoreboard/tools/load_window.py, window 06:46:00 to
    07:26:00). No row is dropped or replaced for load: no rule says when. A window board that falls gets R4's
    re-run like any other; a treated window board has its second row already. Printed as information: the number
    of window boards, how many are among the six, and how many untreated window boards have a first row below or
    above their bar by more than their threshold.
R11. Witness that the switch was on: the smallest untyped "(clearance N)" of each treated board's stored
    board.dsn, first run and re-run, must be 210 (264 on 120-channel-test-board) and above v21's stored value;
    on 3 untreated boards (the first 3 in the bar file's order that are neither treated nor fresh) it must equal
    v21's stored value. A miss stops the verdict.
"""


def sha_text(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def rules_state() -> dict:
    """The bead's two rule texts as they stand in the draft, and READING_RULES, each with its sha256."""
    text = DRAFT.read_text() if DRAFT.exists() else ""
    blocks = re.findall(r"```text\n(.*?)\n```", text, flags=re.S)
    return {"draft": BP.rel(DRAFT), "bead_rule_blocks": len(blocks),
            "pairing_sha256": sha_text(blocks[0])[:12] if blocks else None,
            "rerun_sha256": sha_text(blocks[1])[:12] if len(blocks) > 1 else None,
            "reading_rules_sha256": sha_text(READING_RULES)[:12], "reading_rules_in_draft": READING_RULES in text}


def need_rules(problems: list) -> dict:
    p = SCR / "rules-hash.json"
    if not p.exists():
        problems.append("rules-hash.json is missing: run the step `rules` before a candidate row is read")
        return {}
    stored, now = BP.load(p), rules_state()
    for k in ("pairing_sha256", "rerun_sha256", "reading_rules_sha256"):
        if stored.get(k) != now[k]:
            problems.append(f"{k} is {now[k]}, rules-hash.json holds {stored.get(k)}: a rule changed after it was fixed")
    if not now["reading_rules_in_draft"] or now["bead_rule_blocks"] != 2:
        problems.append("the draft does not hold the bead's two rule texts and READING_RULES")
    return stored


def release_compare(problems: list):
    if (ROOT / "eval/VERSION").read_text().strip() != RELEASE:
        problems.append(f"eval/VERSION is not {RELEASE}")
    if git("status", "--porcelain", "--", "eval"):
        problems.append("eval/ has uncommitted changes")
    diff = git("diff", "--name-only", RELEASE_COMMIT, "HEAD", "--", "eval")
    if diff is None or not set(diff.split()) <= ALLOWED_EVAL_DIFF:
        problems.append(f"eval/ differs from the release commit beyond {sorted(ALLOWED_EVAL_DIFF)}: {diff}")
    sys.path.insert(0, str(ROOT))
    import eval.compare as compare
    if not Path(compare.__file__).resolve().is_relative_to(ROOT) or tuple(compare._SAME) != BP.SAME:
        problems.append("eval.compare is not the main tree's, or its same-condition fields changed")
    return compare


def check_rows(doc: dict, boards: set, bar: dict, champ_meta: dict, what: str, problems: list) -> dict:
    by = VR.one_per_board(doc["rows"], what, problems)
    if set(by) != boards:
        problems.append(f"{what}: boards differ from the expected {len(boards)} ({len(set(by) ^ boards)} off)")
    sha = {b["board"]: b.get("input_sha256") for b in bar["boards"]}
    for name, r in by.items():
        if (r.get("tiers") or {}).get("evaluator") != RELEASE:
            problems.append(f"{what}: {name} was not scored under {RELEASE}")
        if r.get("input_sha256") != sha.get(name):
            problems.append(f"{what}: {name} input sha256 differs from the bar's")
        if r.get("seed") != 0:
            problems.append(f"{what}: {name} seed {r.get('seed')}")
    m = doc["meta"]
    diff = [f for f in BP.SAME if m.get(f) != champ_meta.get(f)]
    if diff:
        problems.append(f"{what}: meta differs from the champion's in {diff}")
    return by


def load_suite(s: dict, compare, problems: list) -> dict:
    sv, folder = s["sv"], s["folder"]
    ch = BP.load(ROOT / "scoreboard/champions.json")
    blk = ch["suites"][sv]
    bar_p = ROOT / blk["champion_results"]
    bar = BP.load(bar_p)
    if (ch.get("evaluator") != RELEASE or blk["champion"] != CHAMPION or bar.get("release") != RELEASE
            or bar["n_runs"] != 3 or BP.sha(bar_p) != blk["champion_results_sha256"]):
        problems.append(f"{sv}: champions.json and the bar file do not name {CHAMPION} under {RELEASE} with 3 runs")
    champ, _ = BP.merge_runs(blk["champion_runs"], expected_sha=blk["champion_runs_sha256"], per_board=3)
    bad = BP.bar_mismatches(champ["rows"], bar, compare)
    if bad:
        problems.append(f"{sv}: the champion's rows differ from the bar file on {len(bad)} boards")
    noise = BP.load(ROOT / f"scoreboard/noise/{RELEASE}-{sv}.json")
    first_p = ROOT / "runs/eval" / FIRST / folder / "summary.json"
    first = BP.load(first_p)
    boards = {b["board"] for b in bar["boards"]}
    if len(first["rows"]) != s["rows"] or len(boards) != s["rows"]:
        problems.append(f"{sv}: expected {s['rows']} rows, first run {len(first['rows'])}, bar {len(boards)}")
    first_by = check_rows(first, boards, bar, champ["meta"], f"{sv} first run", problems)
    if first["meta"].get("suite_role") != blk.get("suite_role"):
        problems.append(f"{sv}: suite role of the run differs from champions.json")
    floors = {g: v["noise_floor"] for g, v in noise["groups"].items()}
    return {"sv": sv, "folder": folder, "bar": bar, "champ": champ, "first": first, "first_by": first_by,
            "floors": floors, "first_sha256": BP.sha(first_p), "bar_file": BP.rel(bar_p),
            "bar_sha256": blk["champion_results_sha256"], "role": blk.get("suite_role")}


def fall_list(entries: list) -> list:
    """R4: boards outside the six whose FIRST row is below the bar by more than the threshold."""
    return sorted(e["board"] for e in entries if e["board"] not in SIX and e["first_run"]["a_down"])


def single_row_rule(entries: list) -> list:
    """R6: a board with one row cannot count as a rise, as up by 0.10 or as became clean; not clean where the
    champion was clean in every run blocks rule 2."""
    for e in entries:
        e["blocks_rule2"], e["one_row"] = False, {}
        if e["n_runs"] == 1:
            e["one_row"] = {"rise": e["rise"], "clean_where_bar_never": e["became_clean"],
                            "not_clean_where_bar_always": e["became_unclean"]}
            e["blocks_rule2"] = e["became_unclean"]
            e["rise"] = e["became_clean"] = e["became_unclean"] = e["rise_010"] = False
            e["counted"] = [k for k in e["counted"] if k in ("fall", "new_T0", "new_T1")]
    return entries


def gain_v22(entries: list, floor: float) -> dict:
    g = VR.gain(entries, floor)
    g["one_row_not_clean_where_bar_always"] = [e["board"] for e in entries if e["blocks_rule2"]]
    g["one_row_clean_where_bar_never"] = [e["board"] for e in entries if e["one_row"].get("clean_where_bar_never")]
    g["one_row_rise"] = [e["board"] for e in entries if e["one_row"].get("rise")]
    g["rules"]["2_became_clean"] = g["rules"]["2_became_clean"] and not g["one_row_not_clean_where_bar_always"]
    return g


def second_rows(dv: dict, falls: list, compare, problems: list) -> tuple[dict, list]:
    """The second rows of the deciding suite: the six from the stored re-run, the fall boards from the fall run."""
    out, used = {}, []
    for run, boards in ((RR, set(SIX)), (FALL, set(falls))):
        if not boards:
            continue
        p = ROOT / "runs/eval" / run / dv["folder"] / "summary.json"
        if not p.exists():
            problems.append(f"{run}: no summary (the re-run of {len(boards)} boards does not exist yet)")
            continue
        doc = BP.load(p)
        m = doc["meta"]
        gate = m.get("canary_gate") or {}
        if (set(m.get("subset") or []) != boards or m.get("evaluator") != RELEASE
                or not str(m.get("eval_commit", "")).startswith(RELEASE_COMMIT)
                or not gate.get("total") or gate.get("flagged") != gate.get("total") or gate.get("false_positives")):
            problems.append(f"{run}: subset, evaluator, eval commit or canary gate is not as expected")
        out |= check_rows(doc, boards, dv["bar"], dv["champ"]["meta"], run, problems)
        used.append({"run": BP.rel(p), "sha256": BP.sha(p), "rows": len(doc["rows"]), "started": m.get("started"),
                     "finished": m.get("finished"), "doc": doc})
    return out, used


def min_clearance(folder: Path):
    """Smallest untyped "(clearance N)" over every board.dsn under a stored board folder (prep.py's reading)."""
    vals = []
    for p in sorted(folder.rglob("board.dsn")):
        vals += [float(x) for x in re.findall(r"\(clearance\s+([0-9.]+)\s*\)", p.read_text(errors="replace"))]
    return min(vals) if vals else None


def witness(dv: dict, problems: list) -> dict:
    """R11."""
    base = ROOT / "runs/eval"
    out = {"treated": {}, "untreated": {}}
    for b in SIX:
        w = {"v22_first": min_clearance(base / STORED / "dev-v2" / b), "v22_rerun": min_clearance(base / RR / "dev-v2" / b),
             "v21": min_clearance(base / V21_STORED / "dev-v2" / b), "expected": WITNESS[b]}
        out["treated"][b] = w
        if not (w["v22_first"] == w["v22_rerun"] == w["expected"] and w["v21"] is not None and w["v21"] < w["expected"]):
            problems.append(f"witness: {b} stored DSN clearance is not as expected: {w}")
    plain = [b["board"] for b in dv["bar"]["boards"] if b["board"] not in SIX and b["board"] not in FRESH][:3]
    for b in plain:
        w = {"v22_first": min_clearance(base / STORED / "dev-v2" / b), "v21": min_clearance(base / V21_STORED / "dev-v2" / b)}
        out["untreated"][b] = w
        if w["v22_first"] is None or w["v22_first"] != w["v21"]:
            problems.append(f"witness: untreated {b} differs from v21's stored DSN clearance: {w}")
    return out


def window_info(entries: list) -> dict:
    p = SCR / "window-dev-v2.json"
    if not p.exists():
        return {"file": None, "note": "no window list was made"}
    d = BP.load(p)
    names = list(d["window_boards"])
    by = {e["board"]: e for e in entries}
    plain = [b for b in names if b in by and b not in SIX and b not in FRESH]   # a fresh board's stored row is not used (R1)
    return {"file": BP.rel(p), "window": d.get("window"), "n": len(names), "of_the_six": sorted(set(names) & set(SIX)),
            "fresh_row_used_instead": sorted(set(names) & set(FRESH)), "untreated": len(plain),
            "untreated_first_row_below_threshold": sorted(b for b in plain if by[b]["first_run"]["a_down"]),
            "untreated_first_row_above_threshold": sorted(b for b in plain if by[b]["first_run"]["a_up"])}


def treated_table(dv: dict, entries: list, compare) -> list:
    champ = compare.group_rows(dv["champ"]["rows"])
    by = {e["board"]: e for e in entries}
    out = []
    for b in SIX:
        e = by[b]
        out.append({"board": b, "bar_T2": e["bar_T2"], "spread": e["spread"], "threshold": e["threshold"],
                    "bar_unconnected_legal_by_run": [(t.get("detail") or {}).get("unconnected_legal") for t in champ[b]],
                    "bar_clean_runs": e["bar_clean_runs"], "use_T2": e["use_T2"], "delta": e["delta"],
                    "rows": [{k: r[k] for k in ("T2", "clean", "unconnected_legal", "deleted_copper", "T3", "runtime_s",
                                               "prune_rounds", "error")} for r in e["runs"]],
                    "counted": e["counted"]})
    return out


def compute(step: str, problems: list) -> dict:
    """Everything the named step needs. `falls` opens no second row."""
    rules = need_rules(problems)
    compare = release_compare(problems)
    VR.CFG = {"vs": VS, "suites": SUITES, "short": SHORT, "task": TASK}
    data = {s["sv"]: load_suite(s, compare, problems) for s in SUITES}
    dv = data["dev-v2"]
    first_only = VR.board_entries(dv["bar"], dv["first_by"], {}, compare)
    falls = fall_list(first_only)
    res = {"rules": rules, "falls": falls, "n_falls": len(falls)}
    if step == "falls":
        return res
    fp = SCR / "falls.json"
    if not fp.exists():
        problems.append("falls.json is missing: run the step `falls` before a second row is opened")
        return res
    stored = BP.load(fp)
    if stored["falls"] != falls or stored["first_sha256"] != dv["first_sha256"]:
        problems.append("the fall list or the first run changed since falls.json was written")
    if len(falls) > MAX_FALL:
        problems.append(f"{len(falls)} boards fall, more than {MAX_FALL}: bead note, the PLAN decides")
    wit = witness(dv, problems)
    sec, used = second_rows(dv, falls, compare, problems)
    if problems:
        return res
    entries = {"dev-v2": single_row_rule(VR.board_entries(dv["bar"], dv["first_by"], sec, compare)),
               "dev-v1": single_row_rule(VR.board_entries(data["dev-v1"]["bar"], data["dev-v1"]["first_by"], {}, compare))}
    e2 = entries["dev-v2"]
    two = sorted(e["board"] for e in e2 if e["n_runs"] == 2)
    if two != sorted(SIX + falls) or any(e["fall"] for e in e2 if e["n_runs"] == 1):
        problems.append("a dev-v2 board has the wrong number of rows, or a one-row board shows a fall")
        return res
    g = gain_v22(e2, dv["floors"]["real"])
    e1 = entries["dev-v1"]
    syn = [e for e in e1 if e["group"] == "synthetic"]
    nv = VR.never_items(entries, syn, data["dev-v1"]["floors"]["synthetic"])
    lg = VR.line_gain(g, nv)
    decs, per_board = {}, {}
    for s in SUITES:
        d = data[s["sv"]]
        rows = d["first"]["rows"] + ([r for u in used for r in u["doc"]["rows"]] if s["decides"] else [])
        dec, pb = VR.rule_a({"meta": d["first"]["meta"], "rows": rows}, d["champ"], compare)
        decs[s["sv"]], per_board[s["sv"]] = dec, pb
    plain = [e for e in e2 if e["board"] not in SIX]
    lo, hi = min(plain, key=lambda e: e["delta"]), max(plain, key=lambda e: e["delta"])
    ext = [{"what": w, "board": e["board"], "bar_T2": e["bar_T2"], "T2": e["use_T2"], "delta": e["delta"],
            "spread": e["spread"], "threshold": e["threshold"], "rows": e["n_runs"]} for w, e in (("largest fall", lo), ("largest rise", hi))]
    allruns = [(sv, e["board"], r) for sv, es in entries.items() for e in es for r in e["runs"]]
    errors = sorted({f"{sv}:{b}" for sv, b, r in allruns if r["error"] or not r["T2_measured"]})
    by2 = {e["board"]: e for e in e2}
    progcc = by2[FRESH[0]]
    bar_pc = next(b for b in dv["bar"]["boards"] if b["board"] == FRESH[0])
    res |= {
        "id": f"{CAND}-{RELEASE}", "candidate": CAND, "line": LINE, "task": TASK, "release": RELEASE,
        "release_commit": RELEASE_COMMIT, "router_commit": ROUTER_COMMIT, "deciding_suite": "dev-v2",
        "line_gain": lg, "rule_A": {"overall": VR.overall(decs), "by_suite": decs},
        "gain": g, "gain_dev_v1_real_informational": gain_v22([e for e in e1 if e["group"] == "real"], data["dev-v1"]["floors"]["real"]),
        "never_a_gain": nv, "clean_counts": VR.clean_counts(e2, dv["bar"]),
        "treated": treated_table(dv, e2, compare), "untreated_extremes": ext, "witness": wit,
        "window": window_info(first_only), "error_rows": errors,
        "prune_rounds_max": max((r["prune_rounds"] or 0) for _, _, r in allruns),
        "prog_cc": {"board": FRESH[0], "bar_T2": progcc["bar_T2"], "bar_T3_by_run": bar_pc.get("T3_by_run"),
                    "bar_clean_runs": progcc["bar_clean_runs"], "v22": progcc["runs"]},
        "rows": {"first": {sv: {"run": f"runs/eval/{FIRST}/{d['folder']}/summary.json", "sha256": d["first_sha256"],
                               "rows": len(d["first"]["rows"])} for sv, d in data.items()},
                 "second": [{k: v for k, v in u.items() if k != "doc"} for u in used],
                 "bar": {sv: {"file": d["bar_file"], "sha256": d["bar_sha256"]} for sv, d in data.items()},
                 "floors": {sv: d["floors"] for sv, d in data.items()}},
        "_entries": entries, "_per_board": per_board,
    }
    return res


def public(res: dict) -> dict:
    return dict(VR.rnd({k: v for k, v in res.items() if not k.startswith("_")}))


def render(rep: dict) -> str:
    f4, yn = VR.f4, VR.yn
    g, lg, ra, nv = rep["gain"], rep["line_gain"], rep["rule_A"], rep["never_a_gain"]
    body = DRAFT.read_text().split("\n", 2)[2]
    L = [f"# {CAND} under {RELEASE} against the {RELEASE} bar of {CHAMPION} ({TASK})", "",
         f"Status: Referee result. Release {RELEASE} ({RELEASE_COMMIT}), router {ROUTER_COMMIT}, cycle {CYCLE}, {TODAY}. "
         f"Generated by {ME}; the numbers are in the .json beside this file.", "",
         "## Verdict", "",
         f"- line_gain: **{lg['verdict']}** ({lg['rule']}); vs {lg['vs']}.",
         f"- rule A: **{ra['overall']}**.",
         "- hidden test: not run (the task orders none; scoreboard/champions.json is unchanged).", ""]
    VR.CFG = {"vs": VS, "suites": SUITES, "short": SHORT, "task": TASK}
    L += ["## Gain rules (dev-v2 decides)", ""] + [x.replace("v16 bar", "v21 bar") for x in VR.gain_lines("dev-v2", g)]
    L += [f"  - one-row boards (R6): not clean where v21 was clean in all 3 runs {len(g['one_row_not_clean_where_bar_always'])} "
          f"({', '.join(g['one_row_not_clean_where_bar_always']) or 'none'}); clean where v21 never was "
          f"{len(g['one_row_clean_where_bar_never'])} ({', '.join(g['one_row_clean_where_bar_never']) or 'none'}); above the "
          f"threshold in the one row {len(g['one_row_rise'])} ({', '.join(g['one_row_rise']) or 'none'}).",
          f"- fall list (R4, first rows only): {rep['n_falls']} ({', '.join(rep['falls']) or 'none'}).",
          f"- never a gain: new T0 failures {len(nv['new_T0_failures'])}, new T1 failures {len(nv['new_T1_failures'])}; "
          f"dev-v1 synthetic mean T2 {f4(nv['synthetic']['use_mean_T2'])} against {f4(nv['synthetic']['bar_mean_T2'])} "
          f"(floor {nv['synthetic']['noise_floor']}): fall {yn(nv['synthetic_fall'])}."]
    gi = rep["gain_dev_v1_real_informational"]
    L += [f"- dev-v1's {gi['n']} real boards (information, one row each): mean T2 {f4(gi['use_mean_T2'])} against "
          f"{f4(gi['bar_mean_T2'])}, difference {f4(gi['diff'], True)} (floor {gi['noise_floor']}).",
          f"- clean boards on dev-v2: v21 {rep['clean_counts']['champion_clean_by_run']} by run, v22 first rows "
          f"{rep['clean_counts']['candidate_clean_first_run']}; evaluator error rows: {len(rep['error_rows'])}; most "
          f"prune rounds {rep['prune_rounds_max']}.", "", "## Rule A (eval.compare.decide as released)", ""]
    L += [VR.dec_line(sv, d) for sv, d in ra["by_suite"].items()]
    L += ["", "## The six treated boards", "",
          "| board | bar T2 (spread) | v21 open by run | v22 T2 first, re-run | open | deleted copper | T3 | runtime s |",
          "|---|---|---|---|---|---|---|---|"]
    for t in rep["treated"]:
        r = t["rows"]
        j = lambda k: ", ".join(str(x[k]) for x in r)  # noqa: E731
        L.append(f"| {t['board'].removeprefix('pcbench__')} | {f4(t['bar_T2'])} ({t['spread']}) | {t['bar_unconnected_legal_by_run']} | "
                 f"{', '.join(f4(x['T2']) for x in r)} | {j('unconnected_legal')} | {j('deleted_copper')} | {j('T3')} | {j('runtime_s')} |")
    L += ["", "## The 50 untreated dev-v2 boards", ""]
    L += [f"- {x['what']}: {x['board']} {f4(x['delta'], True)} (bar {f4(x['bar_T2'])}, v22 {f4(x['T2'])}, spread {x['spread']}, "
          f"threshold {x['threshold']}, {x['rows']} row(s))." for x in rep["untreated_extremes"]]
    w = rep["witness"]
    L += ["", "## Witness (smallest untyped DSN clearance of the stored boards)", "",
          "- treated: " + "; ".join(f"{b.removeprefix('pcbench__')} {v['v22_first']:g} and {v['v22_rerun']:g} (v21 {v['v21']:g})"
                                    for b, v in w["treated"].items()) + ".",
          "- untreated: " + "; ".join(f"{b.removeprefix('pcbench__')} {v['v22_first']:g} (v21 {v['v21']:g})"
                                      for b, v in w["untreated"].items()) + ".",
          "", "## Reading (written after the numbers)", ""] + [f"{i}. {t}" for i, t in enumerate(READING, 1)]
    L += ["", "## Load", ""] + [f"- {t}" for t in LOAD] + ["", "## Not checked", ""] + [f"- {t}" for t in NOT_CHECKED]
    L += ["", "## The rules, fixed before any v22 tier was read", "",
          f"Hashes and time: {json.dumps(rep['rules'])}", "", body]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["rules", "falls", "verdict", "report"])
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    SCR.mkdir(parents=True, exist_ok=True)
    if a.step == "rules":
        st, p = rules_state(), SCR / "rules-hash.json"
        if st["bead_rule_blocks"] != 2:
            print(json.dumps({"problems": ["the draft does not hold the bead's two rule texts: run bar_pairing.py prereg"]}))
            return 1
        if p.exists() or a.check:
            probs: list = []
            need_rules(probs)
            print(json.dumps({"step": "rules", "action": "unchanged" if not probs else "MISMATCH", "problems": probs}))
            return 1 if probs else 0
        if RULES_MARK not in DRAFT.read_text():
            DRAFT.write_text(DRAFT.read_text().rstrip("\n") + "\n\n" + READING_RULES)
        st = rules_state() | {"hashed_at": datetime.datetime.now().isoformat(timespec="seconds"),
                              "note": "written before any row of the candidate was read"}
        p.write_text(json.dumps(st, indent=1) + "\n")
        print(json.dumps(st))
        return 0
    problems: list = []
    res = compute(a.step, problems)
    if a.check or problems:
        print(json.dumps({"step": a.step, "check": a.check, "problems": problems[:8], "n_problems": len(problems),
                          "stage_reached": "verdict" if "line_gain" in res else "falls"}))
        return 1 if problems else 0
    if a.step == "falls":
        fp = SCR / "falls.json"
        doc = {"falls": res["falls"], "first_sha256": BP.sha(ROOT / "runs/eval" / FIRST / "dev-v2/summary.json"),
               "rule": "R4", "written": datetime.datetime.now().isoformat(timespec="seconds")}
        if fp.exists():
            old = BP.load(fp)
            same = old["falls"] == doc["falls"] and old["first_sha256"] == doc["first_sha256"]
            print(json.dumps({"step": "falls", "action": "unchanged" if same else "DIFFERS, not rewritten", "n_falls": len(old["falls"])}))
            return 0 if same else 1
        fp.write_text(json.dumps(doc, indent=1) + "\n")
        print(json.dumps({"step": "falls", "action": "written", "n_falls": len(doc["falls"]), "falls": doc["falls"]}))
        return 0
    rep = public(res)
    sp = SCR / "verdict-summary.json"
    if a.step == "verdict":
        if sp.exists() and BP.load(sp) != json.loads(json.dumps(rep)):
            print(json.dumps({"step": "verdict", "problems": ["verdict-summary.json exists and differs: not rewritten"]}))
            return 1
        sp.write_text(json.dumps(rep, indent=1) + "\n")
        (SCR / "verdict-boards.json").write_text(json.dumps(VR.rnd({"entries": res["_entries"], "rule_A_per_board": res["_per_board"]}), indent=1) + "\n")
        g = rep["gain"]
        print(json.dumps({"line_gain": rep["line_gain"], "rule_A": rep["rule_A"]["overall"],
                          "by_suite": {sv: [d["decision"], d["reason"]] for sv, d in rep["rule_A"]["by_suite"].items()},
                          "dev-v2": {k: g[k] for k in ("bar_mean_T2", "use_mean_T2", "diff", "needed", "rules")},
                          "falls": rep["falls"], "errors": rep["error_rows"], "summary": BP.rel(sp)}))
        return 0
    if not sp.exists() or BP.load(sp) != json.loads(json.dumps(rep)) or not READING:
        print(json.dumps({"step": "report", "problems": ["the summary moved since `verdict`, or READING is empty"]}))
        return 1
    rep |= {"status": "Referee result", "date": TODAY, "cycle": CYCLE, "generated_by": ME, "reading": READING,
            "hidden_test": None, "hidden_test_note": "not run: the task orders no hidden-test call; champions.json unchanged",
            "champions_json": "unchanged", "not_checked": NOT_CHECKED, "load": LOAD}
    STEM.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
    STEM.with_suffix(".md").write_text(render(rep))
    lines = EVALUATED.read_text().splitlines()
    if EVALUATED_LINE not in lines:
        EVALUATED.write_text("\n".join(lines + [EVALUATED_LINE]) + "\n")
    print(json.dumps({"step": "report", "written": [BP.rel(STEM.with_suffix(".json")), BP.rel(STEM.with_suffix(".md"))],
                      "evaluated_line": EVALUATED_LINE, "line_gain": rep["line_gain"]["verdict"], "rule_A": rep["rule_A"]["overall"]}))
    return 0


# Facts from the bead's notes, written before any row was read.
LOAD = [
    "First run (job fr-keepout-v22-e6-20261011-060404, routed under e6, scored again under e7): uptime at launch "
    "06:04:01 load 0.59, 0.50, 0.61, CPU pressure 0.00; the job ended 07:34 with exit code 0. Beside it, on the other "
    "CPU group: the builder's replays 06:46 to 07:15 (1-min load 5.81 at 06:52:53, 7.18 at 07:03:53, 7.76 at 07:14:53) "
    "and the Referee's KiCad DRC batch 07:22:27 to 07:24:01 (load 3.58 at 07:25:37).",
]
LOAD += [
    "Re-run of the six (run fr-keepout@v22-e7-rr, 08:38:44 to 08:51:44, routed and scored under e7): 1-min load in "
    "runs/state/load.tsv 0.38 at 08:31:53, 2.74 at 08:42:34, 1.10 at 08:52:53 (added at the report step).",
    "This step (15:44, load 0.17) read stored rows and routed nothing: the fall list was empty.",
]
# The only text written after the numbers were seen.
READING: list = [
    "line_gain is yes, by rule 1 and by rule 3. Rule 1: dev-v2's mean T2 is 0.9650 against the bar's 0.9512, +0.0138 "
    "where +0.0100 was needed (floor 0.005145). Rule 3: four treated boards are up by 0.10 or more in both rows "
    "(NRC2016_usb_sio +0.1325, srambo_1 +0.1843, dropbot-front-panel +0.2602, 120-channel-test-board +0.1780) and no "
    "board falls beyond its threshold in any row. The fall list from the first rows was empty, so nothing was routed "
    "in this step. Rule 2: no (no board became clean). No new T0 or T1 failure and no evaluator error row; dev-v1's "
    "synthetic mean T2 is the bar's (1.0000).",
    "Rule A is inconclusive: no promotion and no rejection. On dev-v2 four of the five conditions hold. Condition 2 "
    "(not worse) fails on the clean share alone: its paired interval is [-0.0536, 0.0000] (mean -0.0238), while the "
    "T2 interval is [+0.0024, +0.0281] and the T3 interval [-2.90, -0.26] (fewer DRC errors). Boards won / lost / "
    "tied: 13 / 5 / 38. The clean-share loss is three boards that v21 had clean in some of its 3 runs and v22 in none "
    "of its rows: cat-trainer (v21 clean in 2 of 3), deskbot_breakout (1 of 3) and hm-mod-rpi-rtc (1 of 3). No board "
    "that v21 had clean in all 3 runs lost it (condition 4 holds).",
    "Of those three only cat-trainer is a treated board, and there the loss repeats: v21 connected everything in all "
    "3 runs (T2 1.0), v22 leaves 1 connection open in both rows (T2 0.9851, -0.0149; inside the threshold of 0.03, so "
    "not a fall by the rule). deskbot and hm-mod-rpi-rtc are untreated (by the builder's description v22 hands "
    "Freerouting v21's input there; the witness below covers 3 other untreated boards, not these two) and each has "
    "one v22 row whose T2 equals the value v21 had in 2 of its 3 runs (0.970588 and 0.978723). v22's first rows have "
    "16 clean boards; v21's runs had 16, 18 and 18.",
    "The other five treated boards improve in both rows. Open connections, v21's 3 runs -> v22's 2 rows: "
    "4_digit_hex_display 8, 8, 6 -> 1, 4; NRC2016 8, 16, 15 -> 2, 2; srambo_1 24, 26, 23 -> 0, 0; dropbot 47, 64, 49 "
    "-> 0, 0; 120-channel 118, 117, 114 -> 72, 72. DRC errors (T3): 4_digit 2 to 3 -> 0; NRC2016 9 to 11 -> 7; "
    "srambo_1 107 to 109 -> 96; dropbot 40 to 72 -> 24; 120-channel 20 to 22 -> 0. srambo_1 and dropbot are fully "
    "connected and still not clean (96 and 24 DRC errors). No copper was deleted by the scorer on any of the six "
    "(prune rounds 0; the most on any row of either suite is 9). 4_digit_hex_display's two rows differ (0.9907 and "
    "0.9630): it enters the mean with +0.0448 and counts as no rise (the second row is inside its threshold). "
    "Runtime: v21 ran 4_digit, srambo_1, dropbot and NRC2016 for 233 to 264 s; v22 takes 77 to 86 s, 99 to 101 s, "
    "202 to 205 s and 55 to 58 s; cat-trainer 61 to 69 s -> 20 s.",
    "The 50 untreated dev-v2 boards: the largest fall is deskbot_breakout -0.0098 (spread 0.0170, threshold 0.0509), "
    "the largest rise wavegen +0.0068 (spread 0.0314, threshold 0.0942); none is beyond its threshold in its one "
    "row. dev-v1 (guard): all 97 boards tie on every tier, the real mean T2 is the bar's (0.9829); 'inconclusive' is "
    "the most a guard suite can say.",
    "Load window (R10): by file times 26 dev-v2 boards of the stored first run were routed between 06:46 and 07:26 "
    "beside other work. Two are treated (dropbot, srambo_1): their second rows of 08:38 to 08:52 give the same T2 as "
    "the window rows. prog-cc's window row is not used (its first row is the fresh e7 row). Of the other 23 none has "
    "a first row beyond its threshold in either direction. No row was dropped or replaced.",
    "prog-cc-100mA under e7: v22's fresh row is clean (T2 1.0, 0 DRC errors, no flag) and v21's bar has it clean in "
    "all 3 runs; the pad-offset scorer flag of e6 (pcb-t83) is on neither side now.",
    "Witness: each treated board's stored DSN holds a smallest untyped clearance of 210 (264 on 120-channel) in both "
    "v22 runs, above v21's stored value (150 to 190); 3 untreated boards hold v21's value (100, 250, 200). The "
    "switch was on in both runs.",
    "Not decided here: by program.md's Best rule a gain makes fr-keepout-v22 the line's best, which the lead's "
    "ledger records (comms/plans/methods.md). The champion and the pinned inner router stay fr-keepout@v21: rule A "
    "gives no promote decision, so no hidden-test question was asked and scoreboard/champions.json is unchanged. "
    "Two clauses of my own reading rules were not exercised: R4's re-run of a fresh board that falls (no board "
    "fell) and R6's block of rule 2 (no one-row board lost a clean status v21 had in all 3 runs).",
]
NOT_CHECKED: list = [
    "No hidden-test run: the task orders none and rule A gives no promote decision.",
    "Whether cat-trainer's open connection is the switch's effect or chance: both v22 rows agree and all 3 v21 runs "
    "differ from them; the rule allows no further run and none was made.",
    "A single v21 run against v21's own 3-run bar was not put through decide(): whether condition 2's clean-share "
    "test would also fail there is not known from this report.",
    "The DSN of deskbot and hm-mod-rpi-rtc was not compared with v21's (the witness checks 3 other untreated boards).",
    "dev-v1 has no row routed under e7 (v22 treats none of its boards): its 97 rows are the stored boards of the e6 "
    "run scored again. On dev-v2 54 first rows are stored boards scored again, 2 are fresh (prog-cc, badge2016).",
    "E0 (the KiCad DRC JSON kept per scored board): not checked for these rows in this step.",
    "Seed 0 only (the line's seeds are inert); the first run's load window was listed, not removed.",
]

if __name__ == "__main__":
    sys.exit(main())
