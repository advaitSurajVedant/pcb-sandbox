"""pcb-9f4t: the one-run screen word under evaluator e10 (a candidate's single run against the bar's single run on
the same rs suite), with the per-board table. Inputs come from a cfg file; a next screen is a new cfg, never a copy.

RULES (written 2026-10-21 18:44 PDT, before any row of the screened run was tallied; a change is a new tool):
  identity    both runs pass scoreboard/tools/e10_tables.check_identity (meta evaluator e10, meta suite = cfg suite,
              the run tree holds e10's content, the main tree's working files pass the e10 guard). The bar's rows
              sha256 equals cfg bar_rows_sha256 (the published bar table's). The candidate's meta spec command equals
              the bar's command with exactly cfg new_switches appended (the command's other words identical, in
              order). Both row files' sha256 are recorded before anything is tallied. Any problem: no word, no files.
  board set   e9_tables.tally on each run (the suite file's boards, one row each; missing/extra/repeated = problem).
  clean       e9_tables.is_clean AND not e9_tables.censored (a time-capped row is never clean; listed as censored).
  lost        boards clean in the bar's run and not clean in the candidate's. Each is named with the candidate row's
              facts (e10_tables.facts). "noise" beside a lost board when its clean status differs between the given
              e9 runs of the bar's version (cfg e9: clean in at least one and not in all); it still counts as lost.
  new T0/T1   a board whose candidate row has T0_integrity_ok not True while the bar's is True, or candidate T1_shorts
              > 0 or None while the bar's is 0 (None cannot show zero shorts, so it counts).
  mean T2     the evaluator's rule (tally mean_T2: None as 0, over all boards); drop = bar - candidate.
  word        GAIN iff (a cfg key_boards board is clean in the candidate, OR candidate clean >= bar clean + cfg
              need_more) AND no lost board AND no new T0/T1 board AND drop <= cfg max_t2_drop (+1e-9 for rounding).
              Otherwise NO GAIN, naming each failed condition and the boards lost or not gained.
  table       one line per board: band, clean in both, T2, opens, counted errors, status, runtime; "+" gained,
              "-" lost.

Usage: screen_e10.py CFG.json   (writes cfg out + .json/.md; prints one JSON line: ok, problems, word, clean counts)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
from e9_tables import censored, fmt, is_clean, manifest, read_run, tally  # noqa: E402
from e10_tables import check_identity, facts  # noqa: E402


def _p(d: str) -> Path:
    return Path(d) if Path(d).is_absolute() else ROOT / d


def clean_set(kind: str, rows: list[dict]) -> set[str]:
    return {r["board"] for r in rows if is_clean(kind, r) and not censored(kind, r)}


def decide(bar: list[dict], cand: list[dict], man: dict, e9: list[list[dict]], cfg: dict) -> dict:
    """The screen word from rows already identity-checked (see RULES)."""
    tb, tc = tally("dev", bar, man), tally("dev", cand, man)
    probs = [f"bar: {p}" for p in tb.get("problems", [])] + [f"candidate: {p}" for p in tc.get("problems", [])]
    if probs:
        return {"problems": probs}
    band = {b["id"]: b["band"] for b in man["boards"]}
    cb, cc = clean_set("dev", bar), clean_set("dev", cand)
    e9sets = [clean_set("dev", rs) for rs in e9]
    byb, byc = {r["board"]: r for r in bar}, {r["board"]: r for r in cand}
    lost = []
    for b in sorted(cb - cc):
        f = facts(byc[b])
        n9 = sum(b in s for s in e9sets)
        f.update({"band": band[b], "e9_clean_runs": f"{n9} of {len(e9sets)}", "noise": 0 < n9 < len(e9sets)})
        lost.append(f)
    new01 = []
    for b, rc in byc.items():
        xb, xc = byb[b].get("tiers") or {}, rc.get("tiers") or {}
        t0 = xb.get("T0_integrity_ok") is True and xc.get("T0_integrity_ok") is not True
        t1 = xb.get("T1_shorts") == 0 and (xc.get("T1_shorts") is None or xc["T1_shorts"] > 0)
        if t0 or t1:
            new01.append({"board": b, "T0": xc.get("T0_integrity_ok"), "T1": xc.get("T1_shorts")})
    drop = round(tb["mean_T2"] - tc["mean_T2"], 6)
    keys = [k for k in cfg["key_boards"] if k in cc]
    conds = {"key_or_more": bool(keys) or len(cc) >= len(cb) + cfg["need_more"], "no_lost": not lost,
             "no_new_T0_T1": not new01, "mean_T2_drop_ok": drop <= cfg["max_t2_drop"] + 1e-9}
    word = "GAIN" if all(conds.values()) else "NO GAIN"
    per_band = {k: {"bar": sum(band[b] == k for b in cb), "cand": sum(band[b] == k for b in cc)}
                for k in ("small", "medium", "large")}
    return {"word": word, "conditions": conds, "failed": [k for k, v in conds.items() if not v],
            "clean": {"bar": len(cb), "cand": len(cc)}, "clean_per_band": per_band,
            "key_boards_clean": keys, "key_boards_not_clean": [k for k in cfg["key_boards"] if k not in cc],
            "gained": sorted(cc - cb), "lost": lost, "new_T0_T1": sorted(new01, key=lambda x: x["board"]),
            "mean_T2": {"bar": tb["mean_T2"], "cand": tc["mean_T2"], "drop": drop,
                        "cand_uncensored": tc["mean_T2_uncensored"]},
            "censored_cand": tc["censored"], "counted_errors": {"bar": tb["counted_errors"], "cand": tc["counted_errors"]},
            "tally_clean_cand": tc["clean"],
            "boards": [{"board": b, "band": band[b], "bar": facts(byb[b]), "cand": facts(byc[b]),
                        "bar_clean": b in cb, "cand_clean": b in cc} for b in sorted(byc)]}


def markdown(cfg: dict, res: dict, ids: dict) -> str:
    c, m = res["clean"], res["mean_T2"]
    pb = res["clean_per_band"]
    out = [f"# Screen {ids['cand']} vs {ids['bar']} ({cfg['suite']}, e10, one run each)", "",
           f"**Screen word: {res['word']}**" + (f" (failed: {', '.join(res['failed'])})" if res["failed"] else ""), "",
           f"Clean: {c['cand']} vs {c['bar']} of {len(res['boards'])} (small/medium/large "
           f"{pb['small']['cand']}/{pb['medium']['cand']}/{pb['large']['cand']} vs "
           f"{pb['small']['bar']}/{pb['medium']['bar']}/{pb['large']['bar']}). Mean T2 {fmt(m['cand'])} vs "
           f"{fmt(m['bar'])} (drop {m['drop']:+.6f}, limit {cfg['max_t2_drop']}). Counted errors "
           f"{res['counted_errors']['cand']} vs {res['counted_errors']['bar']}.", "",
           f"Key boards clean: {', '.join(res['key_boards_clean']) or 'none'}; not clean: "
           f"{', '.join(res['key_boards_not_clean']) or 'none'}. Gained: {', '.join(res['gained']) or 'none'}.",
           f"New T0/T1 failures: {', '.join(x['board'] for x in res['new_T0_T1']) or 'none'}. "
           f"Censored (time cap) in the candidate: {', '.join(res['censored_cand']) or 'none'}.", "",
           f"Lost (clean in the bar's run, not here): {len(res['lost'])}"]
    for f in res["lost"]:
        ty = ", ".join(f"{k} {v}" for k, v in sorted(f["counted_types"].items())) or "none"
        out.append(f"- {f['board']} ({f['band']}): status {f['status']}, T0 {f['T0']}, T1 {f['T1']}, T2 {fmt(f['T2'])}, "
                   f"opens {f['opens']}, counted errors {f['T3']} ({ty}); clean in {f['e9_clean_runs']} e9 runs of the "
                   f"bar's version" + (" (noise: flips between them; still counts as lost)" if f["noise"] else ""))
    out += ["", "| board | band | chg | clean bar/cand | T2 bar | T2 cand | opens bar/cand | errors bar/cand | status cand "
            "| runtime cand s |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in res["boards"]:
        a, b = r["bar"], r["cand"]
        chg = "+" if r["cand_clean"] and not r["bar_clean"] else ("-" if r["bar_clean"] and not r["cand_clean"] else "")
        out.append(f"| {r['board']} | {r['band']} | {chg} | {'y' if r['bar_clean'] else 'n'}/"
                   f"{'y' if r['cand_clean'] else 'n'} | {fmt(a['T2'])} | {fmt(b['T2'])} | {a['opens']}/{b['opens']} | "
                   f"{a['T3']}/{b['T3']} | {b['status']} | {fmt(b['runtime_s'], 1)} |")
    out += ["", "Rules: scoreboard/tools/screen_e10.py docstring; inputs and row sha256: the .json beside this file."]
    return "\n".join(out) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print((__doc__ or "").split("Usage:")[-1].strip())
        return 2
    cfg = json.loads(_p(argv[0]).read_text())
    man = manifest(cfg["suite"])
    probs, ids, runs = [], {}, {}
    for side in ("bar", "cand"):
        kind, rows, meta, sha = read_run(_p(cfg[side]))
        tree, pr = check_identity(kind, meta, cfg["suite"], None)
        if kind != "dev":
            pr.append(f"kind {kind}, not dev")
        probs += [f"{side}: {p}" for p in pr]
        runs[side] = {"dir": cfg[side], "rows_sha256": sha, "tree": tree, "rows": rows, "meta": meta}
        ids[side] = meta.get("candidate") or _p(cfg[side]).parent.name
    if runs["bar"]["rows_sha256"] != cfg["bar_rows_sha256"]:
        probs.append("bar rows sha256 differs from the published bar table's")
    cb = ((runs["bar"]["meta"].get("spec") or {}).get("command")) or []
    cc = ((runs["cand"]["meta"].get("spec") or {}).get("command")) or []
    if not cb or cc != cb + list(cfg["new_switches"]):
        probs.append(f"candidate command is not the bar's + {cfg['new_switches']}")
    e9 = []
    for d in cfg.get("e9", []):
        _, rs, _, sha = read_run(_p(d))
        e9.append((d, rs, sha))
    res = decide(runs["bar"]["rows"], runs["cand"]["rows"], man, [rs for _, rs, _ in e9], cfg) if not probs else {}
    probs += res.get("problems", [])
    if not probs:
        stem = _p(cfg["out"])
        stem.parent.mkdir(parents=True, exist_ok=True)
        rec = {"tool": "scoreboard/tools/screen_e10.py", "release": "e10", "cfg": cfg,
               "runs": {k: {x: v[x] for x in ("dir", "rows_sha256", "tree")} | {"id": ids[k]} for k, v in runs.items()},
               "e9": [{"dir": d, "rows_sha256": s} for d, _, s in e9],
               "line_gain_screen": {"verdict": res["word"], "rule": "screen word (screen_e10.py RULES)",
                                    "vs": ids["bar"]}, **res}
        stem.with_suffix(".json").write_text(json.dumps(rec, indent=1))
        stem.with_suffix(".md").write_text(markdown(cfg, res, ids))
    print(json.dumps({"ok": not probs, "problems": probs[:5], "word": res.get("word"), "clean": res.get("clean"),
                      "failed": res.get("failed")}))
    return 0 if not probs else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
