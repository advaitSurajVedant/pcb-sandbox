"""Rule A on the champion itself (pcb-7yts): a measurement, no verdict. Stored rows only; nothing is routed.

Question: can the released promote comparison (eval.compare.decide, PROTOCOL section 6) pass one of the champion's
own runs? Each single e7 run of fr-keepout@v21 (c1, c2, c3) is the A side against
  own bar:        B = the rows of all 3 runs (exactly as B was built for fr-keepout-v22's verdict), and
  leave one out:  B = the rows of the other two runs,
on dev-v2 and dev-v1. Control first: v22's published rule A result must come out of this tool's own path.

Steps (in this order):
  rules   write READING into the draft and its sha256 into runs/referee/rule-a-null/rules-hash.json (written once)
  run     guard, control, the 12 calls, result.json (written once; a second run must reproduce it), the report pair

It changes no verdict, no bar, no champion and no pin: nothing under eval/, scoreboard/champions.json,
scoreboard/evaluated.txt or scoreboard/baselines/ is written.
"""
from __future__ import annotations

import argparse
import datetime
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bar_pairing as BP  # noqa: E402
import verdict_rerun as VR  # noqa: E402

ME = "scoreboard/tools/rule_a_null_v21_e7.py"
TASK = "pcb-7yts"
RELEASE, RELEASE_COMMIT, ALLOWED_EVAL_DIFF = "e7", "fdd5eef", {"eval/RELEASES"}
CHAMPION = "fr-keepout@v21"
SUITES = [{"sv": "dev-v2", "rows": 56}, {"sv": "dev-v1", "rows": 97}]
V22_REPORT = ROOT / "scoreboard/reports/2026-10-11-fr-keepout-v22-e7.json"
SCR = ROOT / "runs/referee/rule-a-null"
DRAFT = ROOT / "scoreboard/reports/2026-10-11-rule-a-null-v21-e7-draft.md"
STEM = ROOT / "scoreboard/reports/2026-10-11-rule-a-null-v21-e7"
CONTROL_KEYS = ("decision", "reason", "wins", "losses", "ties", "conditions", "bootstrap")
# the bead's own words for the control on dev-v2 (a second anchor beside the published JSON)
BEAD_CONTROL = {"decision": "inconclusive", "reason": "failed 2_not_worse", "clean_lo": -0.0536, "clean_hi": 0.0,
                "wlt": [13, 5, 38]}
SIDES = ("own bar", "leave one out")

READING = """## Reading (fixed before any decide() output of this measurement was read)
N1. Sides. Control: A = fr-keepout-v22's rows as its verdict built them (reading rule R8 of
    scoreboard/reports/2026-10-11-fr-keepout-v22-e7.md: the first rows of each suite, plus on dev-v2 the second
    rows the published report names), B = the rows of v21's 3 composed e7 runs named in scoreboard/champions.json.
    Own bar, k = 1, 2, 3: A = the rows of run ck alone (one row a board), B = the rows of all 3 runs, built by the
    same call as for v22 (so A's rows are among B's). Leave one out: A = run ck, B = the rows of the other two.
    Every file's sha256 is checked (the champion's against champions.json, v22's against its published report).
N2. The call is eval.compare.decide as released under e7, through the verdict's own wrapper
    (verdict_rerun.rule_a), role from A's run meta (dev-v2 "dev", dev-v1 "guard"), the module's bootstrap
    settings and seed untouched (N_BOOT, SEED, CONF, GATE_EPS as the release has them).
N3. Control. On dev-v2 the decision, the reason, won / lost / tied, the five conditions and the three intervals
    (6 decimals) must equal the published ones, and the bead's words (inconclusive, failed 2_not_worse, clean
    share -.0536 to 0, 13 / 5 / 38). If not: stop, NOT MEASURED, with the difference. The same comparison on
    dev-v1; a difference there only removes dev-v1's lines (reported as not measured).
N4. "Condition 2 fails" = decide() returns conditions["2_not_worse"] false. Its parts, as PROTOCOL.md section 6
    item 2 and eval/compare.py write them: the clean share fails when the lower end of its interval is below
    -GATE_EPS, T2 fails when the lower end of its interval is below -GATE_EPS. T3 is no part of condition 2 in
    the release; its interval is printed as information only.
N5. The reading, in these words and no others: "condition 2 fails for the champion's own run in n of 3 (own bar)
    and m of 3 (leave one out) on dev-v2", for each failing run which part fails, then the same two counts for
    dev-v1. Condition 3 ("improves") is expected to fail for a run against itself and is not the question; the
    table shows it. No proposal to change the rule; v22's verdict is not read again and stands as published.
N6. Table columns: decision, each condition yes / NO, the clean-share mean and interval, the T2 mean and
    interval, won / lost / tied, A's clean count (the sum of A's clean values over the boards), and the boards
    where A's clean value is below B's. v22's published line stands beside them.
N7. A defect seen in decide() goes under "For the lead" as a fact with file and line, nothing more.
"""


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def rules_state() -> dict:
    text = DRAFT.read_text() if DRAFT.exists() else ""
    return {"draft": BP.rel(DRAFT), "reading_sha256": BP.sha_text(READING), "reading_in_draft": READING in text}


def need_rules(problems: list) -> dict:
    p = SCR / "rules-hash.json"
    if not p.exists():
        problems.append("rules-hash.json is missing: run the step `rules` before any decide() call")
        return {}
    stored, now = BP.load(p), rules_state()
    if stored.get("reading_sha256") != now["reading_sha256"] or not now["reading_in_draft"]:
        problems.append("the reading changed after it was hashed, or the draft no longer holds it")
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


def champion(s: dict, problems: list) -> dict:
    """The champion's 3 runs of one suite as champions.json names them (paths, sha256, role)."""
    ch = BP.load(ROOT / "scoreboard/champions.json")
    blk = ch["suites"][s["sv"]]
    paths, shas = blk.get("champion_runs") or [], blk.get("champion_runs_sha256") or []
    if ch.get("evaluator") != RELEASE or blk["champion"] != CHAMPION or len(paths) != 3 or len(shas) != 3:
        problems.append(f"{s['sv']}: champions.json does not name {CHAMPION} under {RELEASE} with 3 runs")
    return {"paths": paths, "shas": shas, "role": blk.get("suite_role"), "rows": s["rows"]}


def side_docs(ch: dict, side: str, k: int, problems: list) -> tuple[dict, dict]:
    """(A, B) for run k (1..3): A = run k alone; B = all 3 runs (own bar) or the other two (leave one out)."""
    idx = [0, 1, 2] if side == "own bar" else [i for i in range(3) if i != k - 1]
    a, _ = BP.merge_runs([ch["paths"][k - 1]], expected_sha=[ch["shas"][k - 1]], per_board=1)
    b, _ = BP.merge_runs([ch["paths"][i] for i in idx], expected_sha=[ch["shas"][i] for i in idx], per_board=len(idx))
    if len(a["rows"]) != ch["rows"] or a["meta"].get("suite_role") != ch["role"]:
        problems.append(f"run c{k}: {len(a['rows'])} rows or role {a['meta'].get('suite_role')}, expected "
                        f"{ch['rows']} and {ch['role']}")
    if any((r.get("tiers") or {}).get("evaluator") != RELEASE for r in a["rows"] + b["rows"]):
        problems.append(f"run c{k} ({side}): a row was not scored under {RELEASE}")
    return a, b


def line(sv: str, side: str, k, a: dict, b: dict, compare, problems: list) -> dict:
    """One decide() call as a table line; N4's parts of condition 2 beside decide()'s own flag."""
    dec, pb = VR.rule_a(a, b, compare)
    boot, cond, eps = dec["bootstrap"], dec["conditions"], compare.GATE_EPS
    parts = [name for name, key in (("clean share", "clean_pass"), ("T2", "T2"))
             if boot[key]["lo"] is None or boot[key]["lo"] < -eps]
    if bool(parts) == cond["2_not_worse"]:
        problems.append(f"{sv} {side} {k}: condition 2 and its two parts disagree")
    return {"suite": sv, "side": side, "run": k, "a_rows": len(a["rows"]), "b_rows": len(b["rows"]),
            "role": dec["suite_role"], "decision": dec["decision"], "reason": dec["reason"], "conditions": cond,
            "cond2_fails": not cond["2_not_worse"], "cond2_failing_parts": parts,
            "clean_share": boot["clean_pass"], "T2": boot["T2"], "T3": boot["T3"],
            "won": dec["wins"], "lost": dec["losses"], "tied": dec["ties"], "per_tier": dec["per_tier"],
            "regressed_boards": dec["regressed_boards"], "a_clean": sum(p["A_clean"] for p in pb),
            "a_clean_below_b": sorted(p["board"] for p in pb if p["A_clean"] < p["B_clean"]),
            "a_clean_above_b": sorted(p["board"] for p in pb if p["A_clean"] > p["B_clean"]),
            "_dec": dec}


def control(sv: str, ch: dict, pub: dict, compare, problems: list) -> dict:
    """N3: v22's published rule A result out of this tool's path."""
    def load(rec):
        p = BP.mp(rec["run"])
        if BP.sha(p) != rec["sha256"]:
            problems.append(f"{rec['run']}: sha256 differs from the published report's")
        return BP.load(p)
    first = load(pub["rows"]["first"][sv])
    rows = list(first["rows"])
    if sv == pub["deciding_suite"]:
        for u in pub["rows"]["second"]:
            rows += load(u)["rows"]
    b, _ = BP.merge_runs(ch["paths"], expected_sha=ch["shas"], per_board=3)
    ln = line(sv, "v22 (control)", "-", {"meta": first["meta"], "rows": rows}, b, compare, problems)
    got = VR.rnd({k: ln["_dec"][k] for k in CONTROL_KEYS})
    want = pub["rule_A"]["by_suite"][sv]
    ln["differs_from_published"] = [k for k in CONTROL_KEYS if got[k] != want.get(k)]
    if sv == "dev-v2":
        c = got["bootstrap"]["clean_pass"]
        ok = (got["decision"] == BEAD_CONTROL["decision"] and got["reason"] == BEAD_CONTROL["reason"]
              and round(c["lo"], 4) == BEAD_CONTROL["clean_lo"] and round(c["hi"], 4) == BEAD_CONTROL["clean_hi"]
              and [got["wins"], got["losses"], got["ties"]] == BEAD_CONTROL["wlt"])
        if not ok:
            ln["differs_from_published"].append("the bead's words")
    ln["reproduces_published"] = not ln["differs_from_published"]
    return ln


def reading(lines: list, suites: list) -> dict:
    """N5's sentences from the table lines."""
    out = {}
    for sv in suites:
        mine = [ln for ln in lines if ln["suite"] == sv and ln["side"] in SIDES]
        n, m = (sum(ln["cond2_fails"] for ln in mine if ln["side"] == side) for side in SIDES)
        out[sv] = {"own_bar_fails": n, "leave_one_out_fails": m,
                   "sentence": f"condition 2 fails for the champion's own run in {n} of 3 (own bar) and {m} of 3 "
                               f"(leave one out) on {sv}",
                   "failing": [f"c{ln['run']} {ln['side']}: {' and '.join(ln['cond2_failing_parts'])}"
                               for ln in mine if ln["cond2_fails"]]}
    return out


def compute(problems: list) -> dict:
    rules = need_rules(problems)
    compare = release_compare(problems)
    pub = BP.load(V22_REPORT)
    if problems:
        return {}
    lines, measured, sources = [], [], {}
    for s in SUITES:
        sv = s["sv"]
        ch = champion(s, problems)
        if problems:
            return {}
        ctl = control(sv, ch, pub, compare, problems)
        lines.append(ctl)
        sources[sv] = {"champion_runs": ch["paths"], "champion_runs_sha256": ch["shas"],
                       "v22_first": pub["rows"]["first"][sv],
                       "v22_second": pub["rows"]["second"] if sv == pub["deciding_suite"] else []}
        if not ctl["reproduces_published"]:
            if sv == "dev-v2":
                problems.append(f"control on dev-v2 differs from the published result in {ctl['differs_from_published']}"
                                ": NOT MEASURED")
                return {"control": VR.rnd({k: v for k, v in ctl.items() if k != "_dec"})}
            continue
        measured.append(sv)
        for side in SIDES:
            for k in (1, 2, 3):
                a, b = side_docs(ch, side, k, problems)
                lines.append(line(sv, side, k, a, b, compare, problems))
    params = {k: getattr(compare, k) for k in ("T2_TOL", "GATE_EPS", "N_BOOT", "SEED", "CONF")}
    return dict(VR.rnd({
        "id": "rule-a-null-v21-e7", "label": "measurement, no verdict", "task": TASK, "champion": CHAMPION,
        "release": RELEASE, "release_commit": RELEASE_COMMIT, "rules": rules, "params": params,
        "suites_measured": measured, "suites_not_measured": [s["sv"] for s in SUITES if s["sv"] not in measured],
        "reading": reading(lines, measured), "lines": [{k: v for k, v in ln.items() if k != "_dec"} for ln in lines],
        "v22_published": {sv: {k: pub["rule_A"]["by_suite"][sv][k] for k in CONTROL_KEYS} for sv in sources},
        "v21_clean_by_run_published": pub["clean_counts"]["champion_clean_by_run"], "sources": sources}))


def iv(b: dict) -> str:
    return "-" if b["mean"] is None else f"{b['mean']:+.4f} [{b['lo']:+.4f}, {b['hi']:+.4f}]"


def short(board: str) -> str:
    return board.split("__", 1)[-1]


FOR_THE_LEAD = [
    "eval/compare.py lines 170-171: condition 2 is two tests, the lower end of the T2 interval and the lower end of "
    "the clean-share interval, each against -GATE_EPS (line 28: 0.005). T3 is no part of it (PROTOCOL.md line 164 "
    "says the same), so the bead's \"clean share, T2 or T3\" has two possible parts, not three.",
    "eval/compare.py line 49 with lines 153 and 158-159: a board's clean value is the share of its rows that are "
    "clean, so against a B side of several rows a board clean in some of B's rows is a fraction, and condition 4 "
    "(line 173) reads only boards clean in every B row.",
    "Table fact, dev-v2: c1 against its own bar has the same clean-share line as v22's published one, mean -.0238, "
    "interval -.0536 to 0, on the same three boards (cat-trainer_teensy_base_pcb, deskbot_breakout, "
    "hm-mod-rpi-rtc_hm-mod-rpi-rtc). These are the 3 dev-v2 boards whose clean status differs between v21's runs "
    "(16 boards are clean in all 3 runs, 37 in none).",
    "Table fact, dev-v2: c2 and c3 each have ONE board below B (by 1/3 against the own bar, by 1/2 with one left "
    "out) and two boards above, a positive mean (+.0119, +.0179), and still a lower end of -.0119 and -.0179: "
    "condition 2 fails. Arithmetic beside it: on 56 boards one board lower by 1/3 moves the mean by 1/168 = .00595, "
    "more than GATE_EPS = .005 (eval/compare.py line 28; the interval is the percentile bootstrap of lines 88-98).",
    "Table fact, dev-v2: c1 with one left out reads reject, by condition 4 (cat-trainer_teensy_base_pcb is clean in "
    "c2 and in c3 and not in c1); c2 with one left out fails condition 2 on T2 as well (lower end -.0061).",
    "Table fact, dev-v1: on all 6 lines the clean-share, T2 and T3 intervals are exactly 0 (mean, lower and upper "
    "end); condition 2 holds on each.",
]
NOT_CHECKED = [
    "Nothing was routed and no DRC ran: every number comes from the stored rows of the 3 composed e7 runs.",
    "Seed 0 only; 3 runs, so each count is out of 3 and carries no interval of its own.",
    "The first v22 run's load window and the runs' CPU times were not read again.",
    "Whether rule A should change: not asked here and not answered.",
]


def render(rep: dict) -> str:
    L = [f"# Rule A on the champion itself: {CHAMPION} under {RELEASE} ({rep['label']})", "",
         f"Task {TASK}. {rep['label'].capitalize()}: no line in scoreboard/evaluated.txt, champions.json untouched, "
         "nothing routed, no hidden-test call. fr-keepout-v22's verdict stands as published.", "", "## Reading", ""]
    for sv in rep["suites_measured"]:
        r = rep["reading"][sv]
        L.append(f"- {r['sentence']}." + (" Failing: " + "; ".join(r["failing"]) + "." if r["failing"] else ""))
    for sv in rep["suites_not_measured"]:
        L.append(f"- {sv}: not measured (the control did not reproduce the published result).")
    L += ["", "## Table", "",
          "Conditions: 1 integrity and no shorts, 2 not worse, 3 improves, 4 no regression, 5 same conditions. "
          "Intervals: mean [lower, upper] of A - B, paired over boards.", "",
          "| suite | A against B | decision | 1 | 2 | 3 | 4 | 5 | clean share | T2 | T3 (information) | won / lost / "
          "tied | A clean | A clean below B |", "|" + "---|" * 14]
    for ln in rep["lines"]:
        who = "v22, published rows (control)" if ln["run"] == "-" else f"c{ln['run']}, {ln['side']}"
        c = ["yes" if v else "NO" for v in ln["conditions"].values()]
        L.append(f"| {ln['suite']} | {who} | {ln['decision']} ({ln['reason']}) | " + " | ".join(c)
                 + f" | {iv(ln['clean_share'])} | {iv(ln['T2'])} | {iv(ln['T3'])} | {ln['won']} / {ln['lost']} / "
                 f"{ln['tied']} | {ln['a_clean']:g} | {len(ln['a_clean_below_b'])} |")
    L += ["", "Boards where A's clean value is below B's:", ""]
    for ln in rep["lines"]:
        if ln["a_clean_below_b"]:
            who = "v22 (control)" if ln["run"] == "-" else f"c{ln['run']}, {ln['side']}"
            L.append(f"- {ln['suite']}, {who}: " + ", ".join(short(b) for b in ln["a_clean_below_b"]))
    ctl = [ln for ln in rep["lines"] if ln["run"] == "-"]
    L += ["", "## Control", ""] + [
        f"- {ln['suite']}: " + ("reproduces the published rule A result (decision, reason, won / lost / tied, the "
                                "five conditions, the three intervals to 6 decimals)" if ln["reproduces_published"]
                                else f"DIFFERS in {ln['differs_from_published']}") + "." for ln in ctl]
    L += ["", f"v21's clean boards by run on dev-v2, as published: {rep['v21_clean_by_run_published']}.", "",
          "## For the lead (facts, no proposal)", ""] + [f"- {x}" for x in FOR_THE_LEAD]
    L += ["", "## Not checked", ""] + [f"- {x}" for x in NOT_CHECKED]
    p = rep["params"]
    L += ["", "## How it was computed", "",
          f"- Tool: {ME} (steps rules, run). eval.compare from the main tree: eval/VERSION = {RELEASE}, eval/ clean, "
          f"only eval/RELEASES differs from the release commit {RELEASE_COMMIT}.",
          f"- Settings as released: N_BOOT {p['N_BOOT']}, SEED {p['SEED']}, CONF {p['CONF']}, GATE_EPS "
          f"{p['GATE_EPS']}, T2_TOL {p['T2_TOL']}.",
          f"- The reading below was hashed at {rep['rules'].get('written')} (sha256 "
          f"{rep['rules'].get('reading_sha256', '')[:12]}), before the first decide() call of this measurement.",
          "- Row files and their sha256: the json beside this file, under sources.", "", READING]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["rules", "run"])
    a = ap.parse_args(argv)
    SCR.mkdir(parents=True, exist_ok=True)
    hp = SCR / "rules-hash.json"
    if a.step == "rules":
        if hp.exists():
            print(json.dumps({"step": "rules", "kept": BP.load(hp), "note": "written once; not replaced"}))
            return 0
        if (SCR / "result.json").exists():
            print(json.dumps({"step": "rules", "problem": "a result exists without a rules hash"}))
            return 1
        now = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        DRAFT.write_text(f"# Rule A on the champion itself: draft ({TASK})\n\nWritten {now}, before any decide() "
                         f"call of this measurement.\n\n{READING}")
        rec = rules_state() | {"written": now, "head": git("rev-parse", "--short", "HEAD")}
        hp.write_text(json.dumps(rec, indent=1) + "\n")
        print(json.dumps({"step": "rules"} | rec))
        return 0
    problems: list = []
    rep = compute(problems)
    rp = SCR / "result.json"
    if not problems and rp.exists() and BP.load(rp) != json.loads(json.dumps(rep)):
        problems.append("result.json exists and this run differs from it")
    if problems:
        print(json.dumps({"step": "run", "problems": problems[:8], "control": rep.get("control")}))
        return 1
    rp.write_text(json.dumps(rep, indent=1) + "\n")
    STEM.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
    STEM.with_suffix(".md").write_text(render(rep))
    print(json.dumps({"step": "run", "control": {ln["suite"]: ln["reproduces_published"] for ln in rep["lines"]
                                                 if ln["run"] == "-"},
                      "reading": {sv: [r["sentence"], r["failing"]] for sv, r in rep["reading"].items()},
                      "decisions": {f"{ln['suite']} c{ln['run']} {ln['side']}": ln["decision"] for ln in rep["lines"]
                                    if ln["run"] != "-"},
                      "report": BP.rel(STEM.with_suffix(".md"))}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
