#!/usr/bin/env python3
"""The verdict on fr-keepout@v23 (router 4e90a05) under e7 against the line's best fr-keepout@v22 (pcb-h8bb).

Routes nothing and scores nothing: it reads stored rows. Steps, in this order:
  rules    copies item 0's (d) text (runs/referee/fr-keepout-v23-e7/note-item0.md) and the lead's ruling on its two
           clauses into the report draft, once, and writes rules-hash.json. Opens no row of any version.
  verdict  refuses unless the job's exit_code reads 0 (before any v23 path is opened); then v22's stored rows, v23's
           two passes on dev-v2 and its dev-v1 run -> line_gain, with rule A beside it as a comparison only; writes
           verdict-summary.json and verdict-boards.json.
  report   recomputes, stops unless the summary equals the stored one, takes the text written after the numbers
           from reading.json (so this file does not change after a score is printed) and writes the report
           (json + md) and the evaluated.txt line.
--check runs every check and computation of the named step, writes nothing and prints no score.
--cfg FILE names a made-up tree (JSON; keys as default_cfg(), "out" is required): every output then goes to that
           folder, scoreboard/ is not written, and the job, witness and rule A parts are off unless the file turns
           them on. A made-up tree may not name the real v23 rows.
The reading rules are the item 0 text, nothing added. Where that text is silent, the choice made here is listed
in runs/referee/fr-keepout-v23-e7/note-tool.md (lettered, for the lead to rule on before a row is opened).

Usage: uv run python scoreboard/tools/verdict_v23_e7.py rules|verdict|report [--check] [--cfg FILE]
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import bar_pairing as BP  # noqa: E402
import verdict_rerun as VR  # noqa: E402

ME = "scoreboard/tools/verdict_v23_e7.py"
RELEASE, RELEASE_COMMIT = "e7", "fdd5eef"
# eval/ files that differ from the release commit and score no dev suite (item 0 (b)); one more = stop
ALLOWED_EVAL_DIFF = {"eval/PROTOCOL.md", "eval/RELEASES", "eval/holdout_place.py", "eval/make_place_v2.py",
                     "eval/suites/place-v2.json", "eval/tests/test_holdout_place.py", "eval/tests/test_p1_release.py",
                     "eval/tests/test_place_v2.py"}
TASK, LINE, CAND, SHORT, ROUTER_COMMIT = "pcb-h8bb", "fr-keepout", "fr-keepout@v23", "v23", "4e90a05"
REF, REF_COMMIT, CHAMPION = "fr-keepout@v22", "5a50705", "fr-keepout@v21"
VS = "fr-keepout@v22 (the line's best; its stored e7 rows: one a board, two on its six treated boards)"
JOB = "fr-keepout-v23-e7-job1-20261012-193309"
P1, P2 = "fr-keepout@v23-e7", "fr-keepout@v23-e7-rr"
SUITES = [{"sv": "dev-v2", "folder": "dev-v2", "decides": True}, {"sv": "dev-v1", "folder": "dev", "decides": False}]
SIX = ["pcbench__cat-trainer_teensy_base_pcb", "pcbench__4_digit_hex_display_4_digit_display",
       "pcbench__NRC2016_usb_sio", "pcbench__srambo_1_srambo_1", "pcbench__kitspace_dropbot-front-panel",
       "pcbench__kitspace_120-channel-test-board"]
FLIP = ["pcbench__cat-trainer_teensy_base_pcb", "pcbench__deskbot_breakout", "pcbench__hm-mod-rpi-rtc_hm-mod-rpi-rtc"]
T2_FLOOR, SPREAD_FACTOR, RISE_BIG, GUARD_FALL, BAND_SE = 0.03, 3.0, 0.10, 0.005, 2.0
CMD_TAIL = ["--mask-clearance", "--grid-rules"]
EPS = BP.EPS
SCR = "runs/referee/fr-keepout-v23-e7"
MADE_UP_OFF = {"job_exit_code": None, "job_record": None, "job_plan": None, "witness": False, "rule_a": False,
               "six": None, "flip": None, "rows": None}

LEAD_RULING = (
    "REVIEW c20261012-174831 (the lead on clauses (i) and (ii) of the text above, as its notes on pcb-h8bb repeat "
    "it): gain rule 2 strict on the 3 flip boards, the as-written reading printed beside it; 'rule 1 not settled' "
    "is a label only.\n"
    "PLAN c20261012-210825 (the lead's note on pcb-h8bb, item (1)): STRICT: the 3 flip boards "
    "cat-trainer_teensy_base_pcb, deskbot_breakout, hm-mod-rpi-rtc do not count towards the 2; AS WRITTEN beside "
    "it; line_gain reads the strict one; the SE and the 2 SE band beside rule 1 are a label only; rule A against "
    "v21's bar is a comparison only.")


def default_cfg() -> dict:
    ev = "runs/eval"
    return {"made_up": False, "out": SCR, "item0_note": f"{SCR}/note-item0.md",
            "draft": "scoreboard/reports/2026-10-12-fr-keepout-v23-e7-draft.md",
            "stem": "scoreboard/reports/2026-10-12-fr-keepout-v23-e7", "evaluated": "scoreboard/evaluated.txt",
            "reading": f"{SCR}/reading.json",
            "ref_first": {"dev-v2": f"{ev}/fr-keepout@v22-e7-c1/dev-v2/summary.json",
                          "dev-v1": f"{ev}/fr-keepout@v22-e7-c1/dev/summary.json"},
            "ref_second": f"{ev}/fr-keepout@v22-e7-rr/dev-v2/summary.json",
            "cand": {"p1": f"{ev}/{P1}/dev-v2/summary.json", "p2": f"{ev}/{P2}/dev-v2/summary.json",
                     "dev-v1": f"{ev}/{P1}/dev/summary.json"},
            "noise": {"dev-v2": "scoreboard/noise/e7-dev-v2.json", "dev-v1": "scoreboard/noise/e7-dev-v1.json"},
            "published": "scoreboard/reports/2026-10-11-fr-keepout-v22-e7.json",
            "job_exit_code": f"runs/jobs/{JOB}/exit_code", "job_record": f"{SCR}/job1-record.json",
            "job_plan": f"{SCR}/job1.json", "witness": True, "rule_a": True, "six": SIX, "flip": FLIP,
            "rows": {"dev-v2": 56, "dev-v1": 97}}


def P(x) -> Path:
    return Path(x) if Path(x).is_absolute() else ROOT / x


def rel(p) -> str:
    p = Path(p)
    return str(p.relative_to(ROOT)) if p.is_absolute() and p.is_relative_to(ROOT) else str(p)


def make_cfg(path) -> dict:
    cfg = default_cfg()
    if path:
        user = json.loads(Path(path).read_text())
        if not user.get("out"):
            raise SystemExit("--cfg needs an 'out' folder")
        out = P(user["out"]).resolve()
        if out.is_relative_to(ROOT / "scoreboard") or out == (ROOT / SCR).resolve():
            raise SystemExit("--cfg: 'out' may not be scoreboard/ or the real run's folder")
        cfg |= MADE_UP_OFF | user
        for x in cfg["cand"].values():
            q = P(x).resolve()
            if q.is_relative_to(ROOT / "runs/eval") and q.relative_to(ROOT / "runs/eval").parts[0].startswith(CAND):
                raise SystemExit("--cfg: a made-up tree may not name the real v23 rows")
        cfg |= {"made_up": True, "out": str(out), "draft": str(out / "draft.md"), "stem": str(out / "report"),
                "evaluated": str(out / "evaluated.txt"), "reading": str(out / "reading.json")}
    return cfg


def sha_text(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def git(*args):
    r = subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


# ---------------------------------------------------------------- rules
def item0_d(cfg: dict) -> str:
    """Item 0's (d) block, verbatim: from its heading line up to the line that starts (e)."""
    p = P(cfg["item0_note"])
    lines = p.read_text().splitlines() if p.exists() else []
    a = next((i for i, x in enumerate(lines) if x.startswith("(d) RUNS AND RE-RUN SET")), None)
    b = next((i for i, x in enumerate(lines) if x.startswith("(e) OFF CHECK")), None)
    return "" if a is None or b is None or b <= a else "\n".join(lines[a:b]).rstrip("\n")


def draft_text(d: str) -> str:
    return (f"# {CAND} under {RELEASE} against the line's best {REF} ({TASK}): the rules, fixed before any v23 row "
            f"was read\n\nStatus: draft (rules only), written by `{ME} rules`.\n\n"
            f"## Reading rules: item 0 (d) of the Referee's note ({SCR}/note-item0.md), verbatim\n\n"
            f"```text\n{d}\n```\n\n## The lead's ruling on its two clauses, as its notes give it\n\n"
            f"```text\n{LEAD_RULING}\n```\n")


def rules_state(cfg: dict) -> dict:
    d, draft, note = item0_d(cfg), P(cfg["draft"]), P(cfg["item0_note"])
    text = draft.read_text() if draft.exists() else ""
    blocks = re.findall(r"```text\n(.*?)\n```", text, flags=re.S)
    return {"draft": rel(draft), "item0_note": rel(note), "item0_note_sha256": BP.sha(note) if note.exists() else None,
            "item0_d_sha256": sha_text(d)[:16], "lead_ruling_sha256": sha_text(LEAD_RULING)[:16],
            "in_draft": bool(d) and blocks == [d, LEAD_RULING]}


def need_rules(cfg: dict, problems: list) -> dict:
    p = P(cfg["out"]) / "rules-hash.json"
    if not p.exists():
        problems.append("rules-hash.json is missing: run the step `rules` before a candidate row is read")
        return {}
    stored, now = BP.load(p), rules_state(cfg)
    for k in ("item0_note_sha256", "item0_d_sha256", "lead_ruling_sha256"):
        if stored.get(k) != now[k]:
            problems.append(f"{k} is {now[k]}, rules-hash.json holds {stored.get(k)}: a rule changed after it was fixed")
    if not now["in_draft"]:
        problems.append("the draft does not hold item 0's (d) text and the lead's ruling as hashed")
    return stored


def release_compare(problems: list):
    if (ROOT / "eval/VERSION").read_text().strip() != RELEASE:
        problems.append(f"eval/VERSION is not {RELEASE}")
    if git("status", "--porcelain", "--", "eval"):
        problems.append("eval/ has uncommitted changes")
    diff = git("diff", "--name-only", RELEASE_COMMIT, "HEAD", "--", "eval")
    if diff is None or not set(diff.split()) <= ALLOWED_EVAL_DIFF:
        problems.append(f"eval/ differs from the release commit beyond the 8 files that score no dev suite: {diff}")
    sys.path.insert(0, str(ROOT))
    import eval.compare as compare
    if not Path(compare.__file__).resolve().is_relative_to(ROOT) or tuple(compare._SAME) != BP.SAME:
        problems.append("eval.compare is not the main tree's, or its same-condition fields changed")
    return compare


# ---------------------------------------------------------------- rows
def scored(row: dict) -> bool:
    """The noise file's censor rule: a row whose status is timeout is listed, never scored."""
    return row.get("status") != "timeout" and isinstance(row.get("tiers"), dict)


def load_rows(path, what: str, boards: set, problems: list, fresh: bool, meta_like=None, sha_by=None) -> dict:
    p = P(path)
    if not p.exists():
        problems.append(f"{what}: {rel(p)} does not exist")
        return {"by": {}, "censored": [], "missing": sorted(boards), "meta": {}, "path": rel(p), "sha256": None}
    doc = BP.load(p)
    by = VR.one_per_board(doc["rows"], what, problems)
    if set(by) - boards:
        problems.append(f"{what}: {len(set(by) - boards)} row(s) of boards outside the expected {len(boards)}")
    m = doc["meta"]
    gate = m.get("canary_gate") or {}
    if fresh and (m.get("evaluator") != RELEASE or not str(m.get("eval_commit", "")).startswith(RELEASE_COMMIT)
                  or not gate.get("total") or gate.get("flagged") != gate.get("total") or gate.get("false_positives")):
        problems.append(f"{what}: evaluator, eval commit or canary gate is not as expected")
    if meta_like is not None:
        diff = [f for f in BP.SAME if m.get(f) != meta_like.get(f)]
        if diff:
            problems.append(f"{what}: meta differs from the reference's in {diff}")
    ok = {b: r for b, r in by.items() if scored(r)}
    for b, r in ok.items():
        if r["tiers"].get("evaluator") != RELEASE:
            problems.append(f"{what}: {b} was not scored under {RELEASE}")
        if r.get("seed") != 0:
            problems.append(f"{what}: {b} seed {r.get('seed')}")
        if sha_by is not None and r.get("input_sha256") != sha_by.get(b):
            problems.append(f"{what}: {b} input sha256 differs from the reference row's")
    return {"by": ok, "censored": sorted(set(by) - set(ok)), "missing": sorted(boards - set(by)), "meta": m,
            "path": rel(p), "sha256": BP.sha(p), "started": m.get("started"), "finished": m.get("finished")}


def fb(row: dict):
    ci = row.get("candidate_info")
    f = ci.get("fallback") if isinstance(ci, dict) else None
    if not isinstance(f, dict):
        return None
    b = f.get("batches")
    return {"before": f.get("before"), "last_batch": b[-1] if isinstance(b, list) and b else b, "after": f.get("after"),
            "tried": f.get("tried"), "added": f.get("added")}


def val(row: dict, compare, tag: str) -> dict:
    return VR.run_val(row, compare) | {"fallback": fb(row), "row": tag}


def entry(name: str, group: str, spread: float, ref_rows: list, cand_rows: list, compare, flip=()) -> dict:
    """One board. ref_rows = v22's rows (1 or 2), cand_rows = [(tag, row)] of v23's scored rows (1 or 2)."""
    ref = [val(r, compare, f"v22-{i + 1}") for i, r in enumerate(ref_rows)]
    runs = [val(r, compare, tag) for tag, r in cand_rows]
    thr = max(T2_FLOOR, SPREAD_FACTOR * spread)
    ref_t2 = VR.mean([r["T2"] for r in ref])
    d = [r["T2"] - ref_t2 for r in runs]
    two = len(runs) == 2   # a board without two scored v23 rows cannot count in v23's favour (rules 2 and 3)
    e = {"board": name, "group": group, "spread": spread, "threshold": thr, "flip_board": name in flip,
         "ref_rows": ref, "n_ref": len(ref), "ref_T2": ref_t2, "ref_clean_rows": sum(r["clean"] for r in ref),
         "runs": runs, "n_runs": len(runs), "use_T2": VR.mean([r["T2"] for r in runs]),
         "became_clean": two and not any(r["clean"] for r in ref) and all(r["clean"] for r in runs),
         "became_unclean": all(r["clean"] for r in ref) and not any(r["clean"] for r in runs),
         "mixed_clean": two and len({r["clean"] for r in runs}) == 2,
         "rise_010": two and all(x >= RISE_BIG - EPS for x in d),
         "rise": two and all(x > thr + EPS for x in d),
         "fall": all(x < -thr - EPS for x in d),
         "new_T0": all(r["T0"] for r in ref) and not all(r["T0"] for r in runs),
         "new_T1": not any((r["T1"] or 0) > 0 for r in ref) and any((r["T1"] or 0) > 0 for r in runs)}
    e["delta"] = e["use_T2"] - ref_t2
    e["counted"] = [k for k in ("rise", "fall", "rise_010", "became_clean", "became_unclean", "mixed_clean", "new_T0",
                                "new_T1") if e[k]]
    return e


def gain(entries: list, floor: float) -> dict:
    """The three Gain rules on the deciding suite's real boards, v22 in the bar's place. Rule 2 twice."""
    n = len(entries)
    ref_mean, use_mean = VR.mean([e["ref_T2"] for e in entries]), VR.mean([e["use_T2"] for e in entries])
    diff, need = use_mean - ref_mean, max(floor, min(0.01, (1 - ref_mean) / 4))
    names = {k: [e["board"] for e in entries if e[k]]
             for k in ("became_clean", "became_unclean", "mixed_clean", "rise_010", "rise", "fall")}
    flips = [e["board"] for e in entries if e["became_clean"] and e["flip_board"]]
    strict = [b for b in names["became_clean"] if b not in flips]
    r2w = len(names["became_clean"]) >= 2 and not names["became_unclean"]
    r2s = len(strict) >= 2 and not names["became_unclean"]
    rules = {"1_mean_T2": diff >= need - EPS, "2_became_clean": r2s,
             "3_rise_010": bool(names["rise_010"]) and not names["fall"]}
    # label only: SE of the difference of the two means from the noise file's per-board sd (rows as independent)
    se = math.sqrt(sum(e["spread"] ** 2 * (1 / e["n_runs"] + 1 / e["n_ref"]) for e in entries)) / n
    near = abs(diff - need) <= BAND_SE * se + EPS
    only1 = not rules["2_became_clean"] and not rules["3_rise_010"]
    return {"n": n, "ref_mean_T2": ref_mean, "use_mean_T2": use_mean, "diff": diff, "needed": need,
            "noise_floor": floor, "rules": rules, "rule2_strict": r2s, "rule2_as_written": r2w,
            "became_clean_strict": strict, "became_clean_flip_boards": flips, "se_diff": se, "band_2se": BAND_SE * se,
            "within_band": near, "rule1_only_decides": only1, "rule1_not_settled": only1 and near,
            "one_row_boards": [e["board"] for e in entries if e["n_runs"] == 1], **names}


def never_items(by_suite: dict, guard: list) -> dict:
    """New T0 or T1 failures in any v23 row of either suite; the guard suite's real and synthetic mean T2."""
    t0 = [f"{sv}:{e['board']}" for sv, es in by_suite.items() for e in es if e["new_T0"]]
    t1 = [f"{sv}:{e['board']}" for sv, es in by_suite.items() for e in es if e["new_T1"]]
    groups = {}
    for g in ("real", "synthetic"):
        es = [e for e in guard if e["group"] == g]
        if es:
            rm, um = VR.mean([e["ref_T2"] for e in es]), VR.mean([e["use_T2"] for e in es])
            groups[g] = {"n": len(es), "ref_mean_T2": rm, "use_mean_T2": um, "diff": um - rm, "bound": GUARD_FALL,
                         "fall": um - rm < -GUARD_FALL - EPS}
    return {"new_T0_failures": t0, "new_T1_failures": t1, "guard": groups,
            "guard_fall": [g for g, v in groups.items() if v["fall"]]}


def line_gain(g: dict, nv: dict) -> dict:
    met = [k for k, v in g["rules"].items() if v]
    why = []
    if nv["new_T0_failures"]:
        why.append("new T0 failure on " + ", ".join(nv["new_T0_failures"]))
    if nv["new_T1_failures"]:
        why.append("new T1 failure on " + ", ".join(nv["new_T1_failures"]))
    for grp in nv["guard_fall"]:
        why.append(f"dev-v1 {grp} mean T2 fell by {-nv['guard'][grp]['diff']:.4f}, more than {GUARD_FALL}")
    beside = ""
    if g["rule2_as_written"] and not g["rule2_strict"]:
        beside += ("; rule 2 as written reads yes only through the flip board(s) "
                   + ", ".join(g["became_clean_flip_boards"]) + ": not settled (the strict reading, which decides, reads no)")
    if why:
        tail = f" (Gain rules met otherwise: {', '.join(met)})" if met else " (no Gain rule met either)"
        return {"verdict": "no", "rule": "never a gain: " + "; ".join(why) + tail + beside, "vs": VS}
    if g["rule1_not_settled"]:
        beside += (f"; rule 1 not settled by these runs (a label only: the rise {g['diff']:+.4f} is within 2 SE = "
                   f"{g['band_2se']:.4f} of the margin {g['needed']:+.4f})")
    if met:
        text = {"1_mean_T2": f"rule 1: real mean T2 {g['diff']:+.4f}, needed {g['needed']:+.4f}",
                "2_became_clean": f"rule 2: {len(g['became_clean_strict'])} real boards outside the flip boards "
                                  "became clean in both rows, 0 became unclean",
                "3_rise_010": f"rule 3: {len(g['rise_010'])} real boards up by 0.10 or more in both rows, 0 falls"}
        return {"verdict": "yes", "rule": "; ".join(text[k] for k in met) + beside, "vs": VS}
    return {"verdict": "no", "rule": "none of the three Gain rules is met" + beside, "vs": VS}


# ---------------------------------------------------------------- the two sides
def load_reference(cfg: dict, compare, problems: list) -> dict:
    """v22's stored rows, the noise files and the published v22 means. Opens no v23 path."""
    out = {}
    for s in SUITES:
        sv = s["sv"]
        noise = BP.load(P(cfg["noise"][sv]))
        boards = set(noise["boards"])
        want = (cfg.get("rows") or {}).get(sv)
        if want is not None and len(boards) != want:
            problems.append(f"{sv}: the noise file holds {len(boards)} boards, expected {want}")
        first = load_rows(cfg["ref_first"][sv], f"{sv} v22 first rows", boards, problems, fresh=False)
        if first["censored"] or first["missing"]:
            problems.append(f"{sv}: v22 has {len(first['censored']) + len(first['missing'])} board(s) without a scored first row")
        out[sv] = {"noise": noise, "boards": boards, "first": first, "ref_rows": {b: [r] for b, r in first["by"].items()},
                   "floors": {g: v["noise_floor"] for g, v in noise["groups"].items()}}
    dv = out["dev-v2"]
    p = P(cfg["ref_second"])
    six = {r["board"] for r in BP.load(p)["rows"]} if p.exists() else set()
    sha = {b: r.get("input_sha256") for b, r in dv["first"]["by"].items()}
    second = load_rows(cfg["ref_second"], "v22 second rows", six, problems, fresh=False, sha_by=sha)
    if second["censored"] or (cfg.get("six") is not None and six != set(cfg["six"])):
        problems.append("v22's second rows are not the scored rows of its six treated boards")
    for b, r in second["by"].items():
        if b in dv["ref_rows"]:
            dv["ref_rows"][b].append(r)
    flip = sorted(dv["noise"]["groups"]["real"].get("clean_flip_boards") or [])
    if cfg.get("flip") is not None and flip != sorted(cfg["flip"]):
        problems.append("the noise file's clean-flip boards are not the 3 the ruling names")
    out["flip"], out["second"] = flip, second
    if problems:
        return out
    pub = BP.load(P(cfg["published"]))
    means = {}
    for sv, grp, want in (("dev-v2", "real", pub["gain"]["use_mean_T2"]),
                          ("dev-v1", "real", pub["gain_dev_v1_real_informational"]["use_mean_T2"]),
                          ("dev-v1", "synthetic", pub["never_a_gain"]["synthetic"]["use_mean_T2"])):
        d = out[sv]
        t2 = [VR.mean([VR.run_val(r, compare)["T2"] for r in rows]) for b, rows in d["ref_rows"].items()
              if d["noise"]["boards"][b]["group"] == grp]
        got = VR.mean(t2) if t2 else None
        means[f"{sv} {grp}"] = {"composed": got, "published": want, "n": len(t2)}
        if got is None or abs(got - want) > 1e-6:
            problems.append(f"the composed v22 mean T2 on {sv} {grp} ({got}) is not the published {want}: stop, no verdict")
    out["published"] = {"file": rel(P(cfg["published"])), "sha256": BP.sha(P(cfg["published"])), "means": means}
    return out


def witness(cfg: dict, cand: dict, ref: dict, problems: list) -> dict:
    """Each board folder's cpu.json: the command ends with the two switches; status started = censored."""
    out = {}
    for key, sv in (("p1", "dev-v2"), ("p2", "dev-v2"), ("dev-v1", "dev-v1")):
        folder, miss, n, started = P(cfg["cand"][key]).parent, [], 0, []
        for b in sorted(ref[sv]["boards"]):
            cpus = [json.loads(q.read_text()) for q in sorted((folder / b).rglob("cpu.json"))]
            n += len(cpus)
            tails = [(c.get("cmd")[-2:] if isinstance(c.get("cmd"), list) else str(c.get("cmd")).split()[-2:]) for c in cpus]
            if not cpus or any(t != CMD_TAIL for t in tails):
                miss.append(b)
            if any(c.get("status") == "started" for c in cpus) and b in cand[key]["by"]:
                started.append(b)
                del cand[key]["by"][b]
                cand[key]["censored"] = sorted(cand[key]["censored"] + [b])
        out[key] = {"boards": len(ref[sv]["boards"]), "cpu_files": n, "command_misses": len(miss), "cpu_status_started": started}
        if miss:
            problems.append(f"witness: {key}: {len(miss)} board folder(s) without a cpu.json command that ends with "
                            f"{' '.join(CMD_TAIL)} (first: {miss[:3]})")
    return out


def job_record(cfg: dict, problems: list) -> dict:
    """The job's record against its plan: three runs done, router pinned (a pin miss fails the run), release e7."""
    rec, plan = BP.load(P(cfg["job_record"])), BP.load(P(cfg["job_plan"]))
    runs, want = rec.get("runs") or [], plan.get("runs") or []
    bad = (rec.get("evaluator") != RELEASE or not str(rec.get("release_commit", "")).startswith(RELEASE_COMMIT)
           or len(runs) != 3 or len(want) != 3
           or any(r.get("status") != "done" or r.get("rc") != 0 or not str(r.get("router_commit", "")).startswith(ROUTER_COMMIT)
                  for r in runs)
           or [(r.get("spec"), r.get("suite")) for r in runs] != [(w.get("spec"), w.get("suite")) for w in want])
    if bad:
        problems.append("the job record does not show the plan's three runs done under e7 with the router at 4e90a05")
    return {"file": rel(P(cfg["job_record"])), "pinned_cpus": rec.get("pinned"), "affinity": rec.get("affinity"),
            "runs": [{k: r.get(k) for k in ("id", "suite", "status", "rows", "censored", "started", "finished",
                                            "load_start", "load_end", "wall_s", "cpu_s")} for r in runs]}


def load_candidate(cfg: dict, ref: dict, problems: list) -> dict:
    dv, d1 = ref["dev-v2"], ref["dev-v1"]
    sha2 = {b: r.get("input_sha256") for b, r in dv["first"]["by"].items()}
    sha1 = {b: r.get("input_sha256") for b, r in d1["first"]["by"].items()}
    cand = {"p1": load_rows(cfg["cand"]["p1"], "v23 pass 1", dv["boards"], problems, True, dv["first"]["meta"], sha2),
            "p2": load_rows(cfg["cand"]["p2"], "v23 pass 2", dv["boards"], problems, True, dv["first"]["meta"], sha2),
            "dev-v1": load_rows(cfg["cand"]["dev-v1"], "v23 dev-v1", d1["boards"], problems, True, d1["first"]["meta"], sha1)}
    if problems:
        return cand
    cand["witness"] = witness(cfg, cand, ref, problems) if cfg.get("witness") else None
    cand["job"] = job_record(cfg, problems) if cfg.get("job_record") else None
    none2 = sorted(b for b in dv["boards"] if b not in cand["p1"]["by"] and b not in cand["p2"]["by"])
    none1 = sorted(d1["boards"] - set(cand["dev-v1"]["by"]))
    if none2:
        problems.append(f"dev-v2: {len(none2)} board(s) with no scored v23 row: stop, no verdict ({none2[:3]})")
    if none1:
        problems.append(f"dev-v1: {len(none1)} board(s) with no scored v23 row: the guard cannot be read, stop ({none1[:3]})")
    return cand


def rule_a_block(cand: dict, compare, problems: list) -> tuple[dict, dict]:
    """eval.compare.decide as released: A = every scored v23 row of the suite, B = v21's 3 composed e7 runs."""
    ch = BP.load(ROOT / "scoreboard/champions.json")
    decs, per = {}, {}
    for s in SUITES:
        sv, blk = s["sv"], ch["suites"][s["sv"]]
        bar_p = ROOT / blk["champion_results"]
        bar = BP.load(bar_p)
        if (ch.get("evaluator") != RELEASE or blk["champion"] != CHAMPION or bar.get("release") != RELEASE
                or bar["n_runs"] != 3 or BP.sha(bar_p) != blk["champion_results_sha256"]):
            problems.append(f"{sv}: champions.json and the bar file do not name {CHAMPION} under {RELEASE} with 3 runs")
        champ, _ = BP.merge_runs(blk["champion_runs"], expected_sha=blk["champion_runs_sha256"], per_board=3)
        if BP.bar_mismatches(champ["rows"], bar, compare):
            problems.append(f"{sv}: the champion's rows differ from the bar file")
        docs = [cand["p1"], cand["p2"]] if s["decides"] else [cand["dev-v1"]]
        if docs[0]["meta"].get("suite_role") != blk.get("suite_role"):
            problems.append(f"{sv}: suite role of the run differs from champions.json")
        rows = [r for d in docs for r in d["by"].values()]
        decs[sv], per[sv] = VR.rule_a({"meta": docs[0]["meta"], "rows": rows}, champ, compare)
    return decs, per


def changed_rows(entries: list) -> list:
    """Boards whose T2 or clean status differs from v22's in any row, or that count under a rule."""
    keys = ("row", "T2", "clean", "unconnected_legal", "T3", "T1", "runtime_s", "prune_rounds", "error", "fallback")
    out = []
    for e in entries:
        if e["counted"] or abs(e["delta"]) > EPS or {r["clean"] for r in e["ref_rows"]} != {r["clean"] for r in e["runs"]}:
            out.append({"board": e["board"], "ref_T2": e["ref_T2"], "use_T2": e["use_T2"], "delta": e["delta"],
                        "threshold": e["threshold"], "flip_board": e["flip_board"], "counted": e["counted"],
                        "v22": [{k: r[k] for k in keys} for r in e["ref_rows"]],
                        "v23": [{k: r[k] for k in keys} for r in e["runs"]]})
    return sorted(out, key=lambda x: x["delta"])


def compute(cfg: dict, problems: list) -> dict:
    res = {"rules": need_rules(cfg, problems), "_stage": "rules"}
    if problems:
        return res
    if cfg.get("job_exit_code"):          # before any v23 path is opened
        p = P(cfg["job_exit_code"])
        code = p.read_text().strip() if p.exists() else None
        if code != "0":
            problems.append(f"the job's exit_code reads {code!r}, not '0': no v23 row is opened, no verdict")
            return res
    elif not cfg["made_up"]:
        problems.append("a real run needs the job's exit_code path")
        return res
    compare = release_compare(problems)
    VR.CFG = {"vs": VS, "suites": SUITES, "short": SHORT, "task": TASK}
    ref = load_reference(cfg, compare, problems)
    res["_stage"] = "reference"
    if problems:
        return res
    cand = load_candidate(cfg, ref, problems)
    res["_stage"] = "candidate"
    if problems:
        return res
    entries = {}
    for sv, keys in (("dev-v2", ("p1", "p2")), ("dev-v1", ("dev-v1",))):
        d = ref[sv]
        entries[sv] = [entry(b, d["noise"]["boards"][b]["group"], d["noise"]["boards"][b]["T2_spread"], d["ref_rows"][b],
                             [(k, cand[k]["by"][b]) for k in keys if b in cand[k]["by"]], compare, ref["flip"])
                       for b in sorted(d["boards"])]
    e2 = [e for e in entries["dev-v2"] if e["group"] == "real"]
    g = gain(e2, ref["dev-v2"]["floors"]["real"])
    g["pass_mean_T2"] = {k: VR.mean(x) if x else None for k in ("p1", "p2")
                         for x in [[r["T2"] for e in e2 for r in e["runs"] if r["row"] == k]]}
    nv = never_items(entries, entries["dev-v1"])
    lg = line_gain(g, nv)
    decs, per = rule_a_block(cand, compare, problems) if cfg.get("rule_a") else (None, None)
    if problems:
        return res
    allruns = [(sv, e["board"], r) for sv, es in entries.items() for e in es for r in e["runs"]]
    side = lambda d: {k: d[k] for k in ("path", "sha256", "censored", "missing", "started", "finished") if k in d}  # noqa: E731
    res |= {"_stage": "verdict", "id": f"{CAND}-{RELEASE}", "candidate": CAND, "line": LINE, "task": TASK,
            "release": RELEASE, "release_commit": RELEASE_COMMIT, "router_commit": ROUTER_COMMIT,
            "reference": REF, "reference_router_commit": REF_COMMIT, "deciding_suite": "dev-v2",
            "rerun_set": "all dev-v2 boards, once (pass 2), fixed before pass 1 was read",
            "line_gain": lg,
            "rule_A": None if decs is None else {"overall": VR.overall(decs), "by_suite": decs,
                                                 "note": f"a comparison against {CHAMPION}'s bar, not a promotion"},
            "comparison_rule_in_force": "eval.compare.decide as released with e7",
            "gain": g, "never_a_gain": nv, "flip_boards": ref["flip"],
            "clean_counts": {"v22_clean_in_all_rows": sum(e["ref_clean_rows"] == e["n_ref"] for e in e2),
                             "v23_clean_by_pass": {k: sum(r["clean"] for e in e2 for r in e["runs"] if r["row"] == k)
                                                   for k in ("p1", "p2")},
                             "v23_clean_in_both_rows": sum(e["n_runs"] == 2 and all(r["clean"] for r in e["runs"]) for e in e2)},
            "changed_boards": changed_rows(e2),
            "error_rows": sorted({f"{sv}:{b}" for sv, b, r in allruns if r["error"] or not r["T2_measured"]}),
            "prune_rounds_max": max((r["prune_rounds"] or 0) for _, _, r in allruns),
            "witness": cand["witness"], "job": cand["job"], "published_v22": ref["published"],
            "rows": {"v22_first": {sv: side(ref[sv]["first"]) for sv in ref if sv.startswith("dev")},
                     "v22_second": side(ref["second"]),
                     "v23": {k: side(cand[k]) for k in ("p1", "p2", "dev-v1")},
                     "noise": {sv: rel(P(cfg["noise"][sv])) for sv in cfg["noise"]},
                     "floors": {sv: ref[sv]["floors"] for sv in ref if sv.startswith("dev")}},
            "_entries": entries, "_per_board": per}
    return res


def public(res: dict) -> dict:
    return dict(VR.rnd({k: v for k, v in res.items() if not k.startswith("_")}))


def render(rep: dict, draft: str) -> str:
    f4, yn = VR.f4, VR.yn
    g, lg, nv, ra = rep["gain"], rep["line_gain"], rep["never_a_gain"], rep["rule_A"]
    r, pm = g["rules"], g["pass_mean_T2"]
    j = lambda xs: ", ".join(x.removeprefix("pcbench__") for x in xs) or "none"  # noqa: E731
    L = [f"# {CAND} under {RELEASE} against the line's best {REF} ({TASK})", "",
         f"Status: Referee result. Release {RELEASE} ({RELEASE_COMMIT}), router {ROUTER_COMMIT} against {REF}'s "
         f"{REF_COMMIT}, {rep['date']}. Generated by {ME}; the numbers are in the .json beside this file.", "",
         "## Verdict", "",
         f"- line_gain: **{lg['verdict']}** ({lg['rule']}); vs {lg['vs']}.",
         f"- rule A (a comparison against {CHAMPION}'s bar, not a promotion): **{ra['overall'] if ra else 'not computed'}**.",
         "- hidden test: not run (the task orders none; scoreboard/champions.json is unchanged).", "",
         f"## Gain rules (dev-v2's {g['n']} real boards decide; v23 has two rows a board, the re-run set is every board)", "",
         f"- mean T2: v22 {f4(g['ref_mean_T2'])}, v23 {f4(g['use_mean_T2'])} (pass 1 alone {f4(pm['p1'])}, pass 2 alone "
         f"{f4(pm['p2'])}), difference {f4(g['diff'], True)}; needed {f4(g['needed'], True)} (noise floor {g['noise_floor']}).",
         f"  - rule 1 (mean T2): **{yn(r['1_mean_T2'])}**. Label only: SE of the difference {g['se_diff']:.4f}, 2 SE "
         f"{g['band_2se']:.4f}; the rise is within 2 SE of the margin: {yn(g['within_band'])}; rule 1 the only rule "
         f"that decides: {yn(g['rule1_only_decides'])}; rule 1 not settled by these runs: {yn(g['rule1_not_settled'])}.",
         f"  - rule 2, strict (flip boards do not count towards the 2; line_gain reads this one): "
         f"**{yn(g['rule2_strict'])}**; became clean outside the flip boards {len(g['became_clean_strict'])} "
         f"({j(g['became_clean_strict'])}); became unclean {len(g['became_unclean'])} ({j(g['became_unclean'])}).",
         f"  - rule 2, as written (beside it): {yn(g['rule2_as_written'])}; became clean {len(g['became_clean'])} "
         f"({j(g['became_clean'])}), of them flip boards {len(g['became_clean_flip_boards'])} "
         f"({j(g['became_clean_flip_boards'])}); clean in exactly one v23 row (neither counts nor blocks) "
         f"{len(g['mixed_clean'])} ({j(g['mixed_clean'])}).",
         f"  - rule 3 (a board up by 0.10 or more in both rows, no board below its threshold in both): "
         f"**{yn(r['3_rise_010'])}**; up by 0.10 {len(g['rise_010'])} ({j(g['rise_010'])}); falls {len(g['fall'])} ({j(g['fall'])}).",
         f"  - boards without two scored v23 rows: {len(g['one_row_boards'])} ({j(g['one_row_boards'])}).",
         f"- never a gain: new T0 failures {len(nv['new_T0_failures'])} ({j(nv['new_T0_failures'])}), new T1 failures "
         f"{len(nv['new_T1_failures'])} ({j(nv['new_T1_failures'])}); dev-v1 guard: "
         + "; ".join(f"{k} mean T2 {f4(v['use_mean_T2'])} against {f4(v['ref_mean_T2'])} (fall beyond {v['bound']}: {yn(v['fall'])})"
                     for k, v in nv["guard"].items()) + ".",
         f"- evaluator error rows: {len(rep['error_rows'])} ({j(rep['error_rows'])}); most prune rounds {rep['prune_rounds_max']}.", ""]
    if ra:
        L += [f"## Rule A ({rep['comparison_rule_in_force']}; a comparison, not a promotion)", ""]
        L += [VR.dec_line(sv, d) for sv, d in ra["by_suite"].items()] + [""]
    L += ["## Boards that differ from v22 (T2, clean status or a counted item)", "",
          "| board | v22 T2 | v23 T2 by row | delta | threshold | clean v22 / v23 | open v22 / v23 | T3 v22 / v23 | counted |",
          "|---|---|---|---|---|---|---|---|---|"]
    k = lambda rows, key: ", ".join(str(x[key]) for x in rows)  # noqa: E731
    for c in rep["changed_boards"]:
        L.append(f"| {c['board'].removeprefix('pcbench__')}{' (flip)' if c['flip_board'] else ''} | {f4(c['ref_T2'])} | "
                 f"{', '.join(f4(x['T2']) for x in c['v23'])} | {f4(c['delta'], True)} | {c['threshold']} | "
                 f"{k(c['v22'], 'clean')} / {k(c['v23'], 'clean')} | {k(c['v22'], 'unconnected_legal')} / "
                 f"{k(c['v23'], 'unconnected_legal')} | {k(c['v22'], 'T3')} / {k(c['v23'], 'T3')} | {', '.join(c['counted']) or '-'} |")
    L += ["", "The fallback's before / last batch / after of each row is in the .json (changed_boards).", "",
          "## Reading (written after the numbers)", ""] + [f"{i}. {t}" for i, t in enumerate(rep["reading"], 1)]
    L += ["", "## Load", ""] + [f"- {t}" for t in rep["load"]] + ["", "## Not checked", ""] + [f"- {t}" for t in rep["not_checked"]]
    L += ["", "## The rules, fixed before any v23 row was read", "", f"Hashes and time: {json.dumps(rep['rules'])}", "",
          draft.split("\n", 2)[2] if draft.count("\n") >= 2 else draft]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["rules", "verdict", "report"])
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--cfg")
    a = ap.parse_args(argv)
    cfg = make_cfg(a.cfg)
    out = P(cfg["out"])
    out.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now().isoformat(timespec="seconds")
    if a.step == "rules":
        hp, draft, d = out / "rules-hash.json", P(cfg["draft"]), item0_d(cfg)
        if not d:
            print(json.dumps({"step": "rules", "problems": ["item 0's (d) text was not found in the note"]}))
            return 1
        if hp.exists() or a.check:
            probs: list = []
            need_rules(cfg, probs)
            print(json.dumps({"step": "rules", "action": "unchanged" if not probs else "MISMATCH", "problems": probs}))
            return 1 if probs else 0
        if draft.exists():
            print(json.dumps({"step": "rules", "problems": ["the draft exists without rules-hash.json: not overwritten"]}))
            return 1
        draft.write_text(draft_text(d))
        job = cfg.get("job_exit_code")
        st = rules_state(cfg) | {"hashed_at": now, "job_exit_code_existed": bool(job) and P(job).exists(),
                                 "note": "written before any row of the candidate was read"}
        hp.write_text(json.dumps(st, indent=1) + "\n")
        print(json.dumps(st))
        return 0
    problems: list = []
    res = compute(cfg, problems)
    if a.check or problems:
        print(json.dumps({"step": a.step, "check": a.check, "problems": problems[:8], "n_problems": len(problems),
                          "stage_reached": res.get("_stage")}))
        return 1 if problems else 0
    rep = public(res)
    sp = out / "verdict-summary.json"
    if a.step == "verdict":
        if sp.exists() and BP.load(sp) != json.loads(json.dumps(rep)):
            print(json.dumps({"step": "verdict", "problems": ["verdict-summary.json exists and differs: not rewritten"]}))
            return 1
        sp.write_text(json.dumps(rep, indent=1) + "\n")
        (out / "verdict-boards.json").write_text(json.dumps(VR.rnd({"entries": res["_entries"],
                                                                    "rule_A_per_board": res["_per_board"]}), indent=1) + "\n")
        g, ra = rep["gain"], rep["rule_A"]
        print(json.dumps({"line_gain": rep["line_gain"], "rule_A": ra and ra["overall"],
                          "by_suite": ra and {sv: [d["decision"], d["reason"]] for sv, d in ra["by_suite"].items()},
                          "dev-v2": {k: g[k] for k in ("ref_mean_T2", "use_mean_T2", "diff", "needed", "rules",
                                                       "rule2_as_written", "se_diff", "within_band", "rule1_not_settled",
                                                       "one_row_boards")},
                          "never": {k: rep["never_a_gain"][k] for k in ("new_T0_failures", "new_T1_failures", "guard_fall")},
                          "errors": rep["error_rows"], "summary": rel(sp)}))
        return 0
    rp = P(cfg["reading"])
    text = BP.load(rp) if rp.exists() else {}
    if not sp.exists() or BP.load(sp) != json.loads(json.dumps(rep)) or not text.get("reading"):
        print(json.dumps({"step": "report", "problems": ["the summary moved since `verdict`, or reading.json holds no reading"]}))
        return 1
    stem = P(cfg["stem"])
    rep |= {"status": "Referee result", "date": now[:10], "cycle": text.get("cycle"), "generated_by": ME,
            "tool_sha256": BP.sha(Path(__file__).resolve()), "reading": text["reading"], "load": text.get("load") or [],
            "not_checked": text.get("not_checked") or [], "hidden_test": None,
            "hidden_test_note": "not run: the task orders no hidden-test call; champions.json unchanged",
            "champions_json": "unchanged"}
    stem.with_suffix(".json").write_text(json.dumps(rep, indent=1) + "\n")
    stem.with_suffix(".md").write_text(render(rep, P(cfg["draft"]).read_text()))
    ev, line = P(cfg["evaluated"]), f"{CAND} {ROUTER_COMMIT}"
    lines = ev.read_text().splitlines() if ev.exists() else []
    if line not in lines:
        ev.write_text("\n".join(lines + [line]) + "\n")
    print(json.dumps({"step": "report", "written": [rel(stem.with_suffix(".json")), rel(stem.with_suffix(".md"))],
                      "evaluated_line": line, "line_gain": rep["line_gain"]["verdict"], "rule_A": rep["rule_A"] and rep["rule_A"]["overall"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
