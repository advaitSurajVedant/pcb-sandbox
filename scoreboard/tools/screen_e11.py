"""pcb-zbd6: the one-run screen word under evaluator e11 for a router-line version's single e11 run against the line's
best's THREE stored e10 runs (the bar), with the per-board table and the added-pour detail. Inputs come from a cfg
file; a next screen is a new cfg, never a copy or an edit of this tool.

RULES (written 2026-10-22 ~01:00 PDT, cycle 20261022-004546-c1, BEFORE the screened run was launched, so before any
of its rows existed. Rule source: the bead pcb-zbd6 (the lead's pre-rule of REVIEW c20261022-002729-c1 and the
note of REVIEW c20261022-001105-c1), program.md "Plateau and pivot rules", and screen_e10.py / gain_e10.py, whose
definitions this tool keeps word for word where they apply. A change is a new tool):
  identity    each bar run passes e10_tables.check_identity (meta evaluator e10, meta suite = cfg suite, its tree
              holds e10's content, the main tree passes the e10 guard or the e11 amendment _e11_live); each bar run's
              rows sha256 = cfg bar_rows_sha256 (the confirm report's, in order). The candidate run: meta evaluator
              e11, meta suite = cfg suite, its tree (meta eval_commit) holds e11's content under
              scoreboard/tools/e11_tree_rule.py (content "e11", no file missing, extra or different), and the main
              tree's working files pass the e11 guard. The 3 bar commands are identical; the candidate's meta spec
              command = the bar's + exactly cfg new_switches (other words identical, in order). Every rows sha256 is
              recorded before anything is tallied. Any problem: no word, no files.
  why e10 rows stand under e11: e11 changed no tier for a board without an added pour (stored e10 rows re-scored
              under e11: 91 of 91 identical in every tier, pcb-nc4l); the lead ruled the bar's e10 rows stand
              (pcb-zbd6, REVIEW c20261022-001105-c1). The bar adds no pour (v37 has no pour switch).
  board set   e9_tables.tally on each run (the suite file's boards, one row each; missing/extra/repeated = problem).
  clean       e9_tables.is_clean AND not e9_tables.censored (a time-capped row is never clean; listed as censored).
              E = boards clean in EVERY bar run; F = flippers, clean in some bar runs but not all; N = clean in none.
              |E| must equal cfg bar_clean_every and F must equal cfg flippers (the lead named them before any v38
              row); otherwise a problem (wrong bar rows), no word.
  lost        E minus the candidate's clean set, each named with the candidate row's facts (e10_tables.facts).
  gained      the candidate's clean set within N. F counts neither way (shown).
  new T0/T1   a board whose candidate row has T0_integrity_ok not True while T0_integrity_ok is True in ANY bar run,
              or candidate T1_shorts > 0 or None while T1_shorts == 0 in ANY bar run (screen_e10's rule; with 3 bar
              runs the stricter reading: one good bar run makes the board's failure "added").
  mean T2     the evaluator's rule (tally mean_T2: None as 0, over all boards). Bar = the mean of the 3 bar run
              means, rounded to 6 places; it must equal cfg bar_mean_T2 (the confirm report's .982213) within 1e-6,
              else a problem. drop = bar - candidate.
  word        GAIN iff (a cfg key_boards board is clean in the candidate OR |gained| >= cfg need_more) AND no lost
              board AND no new T0/T1 board AND drop <= cfg max_t2_drop (+1e-9 for rounding). Otherwise NO GAIN,
              naming each failed condition. Layout / structure numbers decide nothing (the owner's answer of
              2026-10-21, option (a)).
  pours       beside the word, never a condition by itself: per candidate board with tiers.detail.added_zones, the
              number of added zones, how many pass the pour rule, their nets and layers, and the board's T0, T1,
              counted errors (T3) and clean status; "flag" = an added zone on a board whose candidate row has T0 not
              True, T1 > 0 or None, or T3 > 0 (the bead's "any board where an added pour gave a counted error, a
              short or an integrity fail"; the tool names the co-occurrence, it assigns no cause).
  table       one line per board: band, clean in the bar's runs (count of 3) and the candidate, T2, opens, counted
              errors, added zones, status, runtime; "+" gained, "-" lost, "~" a flipper.

Usage: screen_e11.py CFG.json   (writes cfg out + .json/.md; prints one JSON line: ok, problems, word, clean counts)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from e9_tables import censored, fmt, is_clean, manifest, read_run, tally  # noqa: E402
from e10_tables import check_identity, facts  # noqa: E402

RELEASE = "e11"


def _p(d: str) -> Path:
    return Path(d) if Path(d).is_absolute() else ROOT / d


def clean_set(rows: list[dict]) -> set[str]:
    return {r["board"] for r in rows if is_clean("dev", r) and not censored("dev", r)}


def check_e11(meta: dict, suite: str) -> tuple[str | None, list[str]]:
    import e11_tree_rule

    probs, tree = [], meta.get("eval_commit")
    if meta.get("evaluator") != RELEASE or meta.get("suite") != suite:
        probs.append(f"meta evaluator {meta.get('evaluator')} suite {meta.get('suite')}")
    if not tree:
        return None, probs + ["no eval_commit in meta"]
    v = e11_tree_rule.read(ROOT, tree)
    if v.get("content") != RELEASE or v.get("n_missing") or v.get("n_extra") or v.get("n_wrong"):
        probs.append(f"tree {tree} does not hold e11's content")
    if not e11_tree_rule.read(ROOT, None).get("ok"):
        probs.append("main tree's working files fail the e11 guard")
    return tree, probs


def pours_of(r: dict) -> list[dict]:
    return list(((r.get("tiers") or {}).get("detail") or {}).get("added_zones") or [])


def decide(bars: list[list[dict]], cand: list[dict], man: dict, cfg: dict) -> dict:
    """The screen word from rows already identity-checked (see RULES)."""
    tbs = [tally("dev", rs, man) for rs in bars]
    tc = tally("dev", cand, man)
    probs = [f"bar r{i + 1}: {p}" for i, t in enumerate(tbs) for p in t.get("problems", [])]
    probs += [f"candidate: {p}" for p in tc.get("problems", [])]
    if probs:
        return {"problems": probs}
    band = {b["id"]: b["band"] for b in man["boards"]}
    sets = [clean_set(rs) for rs in bars]
    E, U = set.intersection(*sets), set.union(*sets)
    F, cc = U - E, clean_set(cand)
    N = set(band) - U
    if len(E) != cfg["bar_clean_every"] or F != set(cfg["flippers"]):
        return {"problems": [f"bar sets differ from cfg: every {len(E)}, flippers {sorted(F)}"]}
    bar_mean = round(sum(t["mean_T2"] for t in tbs) / len(tbs), 6)
    if abs(bar_mean - cfg["bar_mean_T2"]) > 1e-6:
        return {"problems": [f"bar mean of run means {bar_mean} != cfg {cfg['bar_mean_T2']}"]}
    byb = [{r["board"]: r for r in rs} for rs in bars]
    byc = {r["board"]: r for r in cand}
    lost = []
    for b in sorted(E - cc):
        f = facts(byc[b])
        f["band"] = band[b]
        lost.append(f)
    gained = sorted(cc & N)
    new01 = []
    for b, rc in byc.items():
        xc = rc.get("tiers") or {}
        xbs = [(m[b].get("tiers") or {}) for m in byb]
        t0 = any(x.get("T0_integrity_ok") is True for x in xbs) and xc.get("T0_integrity_ok") is not True
        t1 = any(x.get("T1_shorts") == 0 for x in xbs) and (xc.get("T1_shorts") is None or xc["T1_shorts"] > 0)
        if t0 or t1:
            new01.append({"board": b, "T0": xc.get("T0_integrity_ok"), "T1": xc.get("T1_shorts")})
    drop = round(bar_mean - tc["mean_T2"], 6)
    keys = [k for k in cfg["key_boards"] if k in cc]
    conds = {"key_or_more": bool(keys) or len(gained) >= cfg["need_more"], "no_lost": not lost,
             "no_new_T0_T1": not new01, "mean_T2_drop_ok": drop <= cfg["max_t2_drop"] + 1e-9}
    word = "GAIN" if all(conds.values()) else "NO GAIN"
    pours = []
    for b in sorted(byc):
        z = pours_of(byc[b])
        if not z:
            continue
        f = facts(byc[b])
        flag = f["T0"] is not True or f["T1"] is None or (f["T1"] or 0) > 0 or (f["T3"] or 0) > 0
        pours.append({"board": b, "band": band[b], "added": len(z), "pass_rule": sum(bool(x.get("ok")) for x in z),
                      "nets": sorted({str(x.get("net")) for x in z}),
                      "layers": sorted({str(y) for x in z for y in (x.get("layers") or [])}),
                      "why_failed": [x.get("why") for x in z if not x.get("ok")][:3],
                      "T0": f["T0"], "T1": f["T1"], "T3": f["T3"], "clean": b in cc, "flag": flag})
    per_band = {k: {"bar_every": sum(band[b] == k for b in E), "cand": sum(band[b] == k for b in cc)}
                for k in ("small", "medium", "large")}
    return {"word": word, "conditions": conds, "failed": [k for k, v in conds.items() if not v],
            "clean": {"bar_every": len(E), "bar_per_run": [len(s) for s in sets], "cand": len(cc)},
            "clean_per_band": per_band, "flippers": sorted(F),
            "flippers_cand_clean": sorted(F & cc),
            "key_boards_clean": keys, "key_boards_not_clean": [k for k in cfg["key_boards"] if k not in cc],
            "gained": gained, "lost": lost, "new_T0_T1": sorted(new01, key=lambda x: x["board"]),
            "mean_T2": {"bar_mean_of_run_means": bar_mean, "bar_per_run": [t["mean_T2"] for t in tbs],
                        "cand": tc["mean_T2"], "drop": drop, "cand_uncensored": tc["mean_T2_uncensored"]},
            "censored_cand": tc["censored"], "counted_errors": {"bar_per_run": [t["counted_errors"] for t in tbs],
                                                                "cand": tc["counted_errors"]},
            "pours": pours, "pour_flags": [p["board"] for p in pours if p["flag"]],
            "boards": [{"board": b, "band": band[b], "bar_clean_runs": sum(b in s for s in sets),
                        "bar_r1": facts(byb[0][b]), "cand": facts(byc[b]), "cand_clean": b in cc,
                        "added_zones": len(pours_of(byc[b]))} for b in sorted(byc)]}


def markdown(cfg: dict, res: dict, ids: dict) -> str:
    c, m, pb = res["clean"], res["mean_T2"], res["clean_per_band"]
    out = [f"# Screen {ids['cand']} (e11, one run) vs {cfg['bar_name']} (e10, 3 runs), {cfg['suite']}", "",
           f"**Screen word: {res['word']}**" + (f" (failed: {', '.join(res['failed'])})" if res["failed"] else ""), "",
           f"Clean: {c['cand']} of {len(res['boards'])} (small/medium/large {pb['small']['cand']}/{pb['medium']['cand']}/"
           f"{pb['large']['cand']}) vs the bar's {c['bar_every']} clean in every run ({pb['small']['bar_every']}/"
           f"{pb['medium']['bar_every']}/{pb['large']['bar_every']}; per run {'/'.join(map(str, c['bar_per_run']))}). "
           f"Mean T2 {fmt(m['cand'])} vs {fmt(m['bar_mean_of_run_means'])} (drop {m['drop']:+.6f}, limit "
           f"{cfg['max_t2_drop']}). Counted errors {res['counted_errors']['cand']} vs "
           f"{'/'.join(map(str, res['counted_errors']['bar_per_run']))}.", "",
           f"Key boards clean: {', '.join(res['key_boards_clean']) or 'none'}; not clean: "
           f"{', '.join(res['key_boards_not_clean']) or 'none'}. Gained (clean in no bar run, clean here): "
           f"{', '.join(res['gained']) or 'none'}. Flippers (count neither way): {', '.join(res['flippers'])}; clean "
           f"here: {', '.join(res['flippers_cand_clean']) or 'none'}.",
           f"New T0/T1 failures: {', '.join(x['board'] for x in res['new_T0_T1']) or 'none'}. "
           f"Censored (time cap) in the candidate: {', '.join(res['censored_cand']) or 'none'}.", "",
           f"Lost (clean in every bar run, not here): {len(res['lost'])}"]
    for f in res["lost"]:
        ty = ", ".join(f"{k} {v}" for k, v in sorted(f["counted_types"].items())) or "none"
        out.append(f"- {f['board']} ({f['band']}): status {f['status']}, T0 {f['T0']}, T1 {f['T1']}, T2 {fmt(f['T2'])}, "
                   f"opens {f['opens']}, counted errors {f['T3']} ({ty})")
    out += ["", f"Added pours (boards with an added zone: {len(res['pours'])}; flagged with a T0 fail, a short or a "
            f"counted error: {', '.join(res['pour_flags']) or 'none'}):"]
    for p in res["pours"]:
        out.append(f"- {p['board']} ({p['band']}): {p['added']} added, {p['pass_rule']} pass the pour rule; nets "
                   f"{', '.join(p['nets'])}; layers {', '.join(p['layers'])}; T0 {p['T0']}, T1 {p['T1']}, counted "
                   f"errors {p['T3']}, clean {'yes' if p['clean'] else 'no'}"
                   + (f"; failed: {'; '.join(map(str, p['why_failed']))}" if p["why_failed"] else ""))
    out += ["", "| board | band | chg | clean bar runs/cand | T2 bar r1 | T2 cand | opens bar r1/cand | errors bar r1/cand "
            "| pours | status cand | runtime cand s |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["boards"]:
        a, b = r["bar_r1"], r["cand"]
        chg = ("+" if r["board"] in res["gained"] else "-" if any(x["board"] == r["board"] for x in res["lost"])
               else "~" if r["board"] in res["flippers"] else "")
        out.append(f"| {r['board']} | {r['band']} | {chg} | {r['bar_clean_runs']}/{'y' if r['cand_clean'] else 'n'} | "
                   f"{fmt(a['T2'])} | {fmt(b['T2'])} | {a['opens']}/{b['opens']} | {a['T3']}/{b['T3']} | "
                   f"{r['added_zones']} | {b['status']} | {fmt(b['runtime_s'], 1)} |")
    out += ["", "Rules: scoreboard/tools/screen_e11.py docstring; inputs and row sha256: the .json beside this file."]
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print((__doc__ or "").split("Usage:")[-1].strip())
        return 2
    cfg = json.loads(_p(argv[0]).read_text())
    man = manifest(cfg["suite"])
    probs, bars, cmds = [], [], []
    for i, d in enumerate(cfg["bar"]):
        kind, rows, meta, sha = read_run(_p(d))
        tree, pr = check_identity(kind, meta, cfg["suite"], None)
        if kind != "dev":
            pr.append(f"kind {kind}, not dev")
        if sha != cfg["bar_rows_sha256"][i]:
            pr.append("rows sha256 differs from the confirm report's")
        probs += [f"bar r{i + 1}: {p}" for p in pr]
        bars.append({"dir": d, "rows_sha256": sha, "tree": tree, "rows": rows,
                     "id": meta.get("candidate") or _p(d).parent.name})
        cmds.append(((meta.get("spec") or {}).get("command")) or [])
    kind, crows, cmeta, csha = read_run(_p(cfg["cand"]))
    ctree, pr = check_e11(cmeta, cfg["suite"])
    if kind != "dev":
        pr.append(f"kind {kind}, not dev")
    probs += [f"candidate: {p}" for p in pr]
    cc = ((cmeta.get("spec") or {}).get("command")) or []
    if not cmds[0] or any(c != cmds[0] for c in cmds) or cc != cmds[0] + list(cfg["new_switches"]):
        probs.append(f"commands: bar runs differ, or the candidate's is not the bar's + {cfg['new_switches']}")
    ids = {"cand": cmeta.get("candidate") or _p(cfg["cand"]).parent.name}
    res = decide([b["rows"] for b in bars], crows, man, cfg) if not probs else {}
    probs += res.get("problems", [])
    if not probs:
        stem = _p(cfg["out"])
        stem.parent.mkdir(parents=True, exist_ok=True)
        rec = {"tool": "scoreboard/tools/screen_e11.py", "release": RELEASE, "cfg": cfg,
               "runs": {"bar": [{k: b[k] for k in ("dir", "rows_sha256", "tree", "id")} for b in bars],
                        "cand": {"dir": cfg["cand"], "rows_sha256": csha, "tree": ctree, "id": ids["cand"]}},
               "line_gain_screen": {"verdict": res["word"], "rule": "screen word (screen_e11.py RULES)",
                                    "vs": cfg["bar_name"]}, **res}
        stem.with_suffix(".json").write_text(json.dumps(rec, indent=1))
        stem.with_suffix(".md").write_text(markdown(cfg, res, ids))
    print(json.dumps({"ok": not probs, "problems": probs[:5], "word": res.get("word"), "clean": res.get("clean"),
                      "failed": res.get("failed"), "pour_flags": res.get("pour_flags")}))
    return 0 if not probs else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
