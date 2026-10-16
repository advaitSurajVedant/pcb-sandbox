"""pcb-u99l: the SCREEN word for one run of a placement-line version against the line's e9 best on place-v2.

RULES (written 2026-10-15 18:35, before this tool or the Referee read any row of the screened run; the job's own
summary line, clean 13 and mean T2 .920513, had been seen. A change is a new tool, never an edit):
  input      a place table JSON written by scoreboard/tools/e9_tables.py that holds both runs (BEST and CAND, run ids
             as named there). Each run's rows file is read again; its sha256 must equal the table's and the clean
             total recomputed from the rows must equal the table's, else a problem and no word.
  clean      P0_ok and tiers.clean_pass (e9_tables.is_clean, kind place). Size band per board from the suite file
             (small <= 120 pads, medium 121-250, large > 250). Boards: the same set in both runs, else a problem.
  gained     boards clean in CAND and not in BEST; lost = clean in BEST and not in CAND; both per band.
  T0/T1      a board fails when tiers.T0_integrity_ok is not True or tiers.T1_shorts > 0 (eval/place_suite.summarize).
             Added = boards that fail in CAND and not in BEST.
  mean T2    the evaluator's rule (eval/place_suite.summarize: T2 with None as 0, over every row), each run's mean
             rounded to 6 places; change = CAND - BEST.
  layout     the four layout numbers of the version (tiers.detail.layout.version) over the boards clean in BOTH runs
             (e9_place_best.paired_layout: a None on either side drops that board from that number), means rounded to
             6 places. Better = higher side_by_side, lower wasted_mm2, via_spots, area_per_join_mm2. Equal = no side.
             Beside: each run's numbers next to the designer's (e9_place_best.beside).
  guards     G = no board lost, no T0/T1 failure added, mean T2 change >= -0.005 (program.md, Plateau and pivot rules).
             G applies to both ways of passing: program.md's first bullet frames a gain, the layout sentence replaces
             only its clean-count part. The JSON also says whether way (b) would pass without the no-lost guard, so a
             different reading can be read off without a new tool.
  word       SCREEN PASS when G holds and either
             (a) CAND's clean total is at least 2 above BEST's, or its large-band clean count at least 1 above; or
             (b) the clean totals are equal and the layout is better on at least 2 numbers and worse on none
                 (no board clean in both = no layout, (b) fails).
             Else SCREEN FAIL, with each failed condition named.
  scope      one run each: a screen. PASS = 2 more runs of CAND, then a line_gain verdict after 3 (a later tool).
             FAIL = no more runs. No promotion, no line_gain verdict here.

Usage: e9_screen.py TABLE_JSON OUT_STEM BEST_RUN CAND_RUN
       writes OUT_STEM.json and OUT_STEM.md; prints one JSON line.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import e9_place_best as pb  # noqa: E402
import e9_tables as et  # noqa: E402

LAYOUT = pb.LAYOUT
BANDS = et.BANDS
T2_FLOOR = -0.005


def fails_t0t1(r: dict) -> bool:
    t = r.get("tiers") or {}
    return t.get("T0_integrity_ok") is not True or (t.get("T1_shorts") or 0) > 0


def mean_t2(rows: list[dict]) -> float | None:
    if not rows:
        return None
    return round(sum(((r.get("tiers") or {}).get("T2_legal_completion") or 0.0) for r in rows) / len(rows), 6)


def compare(rows_best: list[dict], rows_cand: list[dict], band: dict) -> dict:
    """Every number the word needs; no word yet."""
    best = {r["board"]: r for r in rows_best}
    cand = {r["board"]: r for r in rows_cand}
    if set(best) != set(cand) or len(best) != len(rows_best) or len(cand) != len(rows_cand):
        return {"problems": [f"board sets differ: only best {sorted(set(best) - set(cand))[:5]}, "
                             f"only cand {sorted(set(cand) - set(best))[:5]} (or a repeated row)"]}
    cb = {b for b, r in best.items() if et.is_clean("place", r)}
    cc = {b for b, r in cand.items() if et.is_clean("place", r)}
    out: dict = {"n": len(best)}
    out["clean"] = {"best": len(cb), "cand": len(cc)}
    out["clean_bands"] = {b: {"best": sum(band[x] == b for x in cb), "cand": sum(band[x] == b for x in cc)}
                          for b in BANDS}
    out["gained"] = sorted(cc - cb)
    out["lost"] = sorted(cb - cc)
    out["gained_bands"] = {b: sum(band[x] == b for x in out["gained"]) for b in BANDS}
    out["lost_bands"] = {b: sum(band[x] == b for x in out["lost"]) for b in BANDS}
    fb = {b for b, r in best.items() if fails_t0t1(r)}
    fc = {b for b, r in cand.items() if fails_t0t1(r)}
    out["t0t1_fail"] = {"best": sorted(fb), "cand": sorted(fc)}
    out["t0t1_added"] = sorted(fc - fb)
    mb, mc = mean_t2(rows_best), mean_t2(rows_cand)
    out["mean_T2"] = {"best": mb, "cand": mc, "change": None if mb is None or mc is None else round(mc - mb, 6)}
    out["paired"] = pb.paired_layout(rows_best, rows_cand)  # A = BEST, B = CAND
    return out


def layout_sides(paired: dict) -> dict:
    better = {"best": [], "cand": []}
    for k in LAYOUT:
        u, v = paired[k]["A"], paired[k]["B"]
        if u is None or v is None or u == v:
            continue
        cand_wins = (v > u) if k in pb.HIGHER_BETTER else (v < u)
        better["cand" if cand_wins else "best"].append(k)
    return better


def word(c: dict) -> dict:
    fails = []
    if c["lost"]:
        fails.append(f"lost {len(c['lost'])} board(s) clean for the best")
    if c["t0t1_added"]:
        fails.append(f"added {len(c['t0t1_added'])} T0/T1 failure(s)")
    ch = c["mean_T2"]["change"]
    if ch is None or ch < T2_FLOOR:
        fails.append(f"mean T2 change {ch} below {T2_FLOOR}")
    guards = not fails
    d_clean = c["clean"]["cand"] - c["clean"]["best"]
    d_large = c["clean_bands"]["large"]["cand"] - c["clean_bands"]["large"]["best"]
    way_a = d_clean >= 2 or d_large >= 1
    sides = layout_sides(c["paired"]) if c["paired"]["boards"] else {"best": [], "cand": []}
    way_b = d_clean == 0 and bool(c["paired"]["boards"]) and len(sides["cand"]) >= 2 and not sides["best"]
    res = {"guards": guards, "clean_change": d_clean, "large_change": d_large, "way_a": way_a, "way_b": way_b,
           "layout_better": sides, "boards_clean_in_both": len(c["paired"]["boards"])}
    # the other reading of way (b): the no-lost guard not applied to it (other guards kept)
    other = [f for f in fails if not f.startswith("lost")]
    res["way_b_without_lost_guard"] = way_b and not other
    if guards and (way_a or way_b):
        res["word"] = "SCREEN PASS"
        res["rule"] = "a (clean boards)" if way_a else "b (equal clean boards, layout)"
        return res
    if not way_a:
        fails.append(f"clean change {d_clean:+d} (needs +2) and large change {d_large:+d} (needs +1)")
    if not way_b:
        fails.append("layout way not met" + ("" if d_clean == 0 else " (clean totals differ)")
                     + (f": cand better on {sides['cand']}, best better on {sides['best']}" if d_clean == 0 else ""))
    res["word"] = "SCREEN FAIL"
    res["rule"] = "; ".join(fails)
    return res


def fmt(x, nd=4) -> str:
    return "-" if x is None else (f"{x:+.{nd}f}" if nd == -1 else f"{x:.{nd}f}")


def markdown(res: dict, suite: str) -> str:
    c, w = res["compare"], res["word"]
    cb = c["clean_bands"]
    md = [f"# SCREEN: {res['cand']} vs the placement line's e9 best {res['best']} ({suite}, one run each)", "",
          f"Word: **{w['word']}** ({w['rule']}).", "",
          "| | small | medium | large | clean | mean T2 | T0/T1 failures |", "|---|---|---|---|---|---|---|"]
    for side, name in (("best", res["best"]), ("cand", res["cand"])):
        md.append(f"| {name} | {cb['small'][side]} | {cb['medium'][side]} | {cb['large'][side]} | "
                  f"{c['clean'][side]} of {c['n']} | {fmt(c['mean_T2'][side])} | {len(c['t0t1_fail'][side])} |")
    md += ["", f"Gained ({len(c['gained'])}): {', '.join(c['gained']) or 'none'}.",
           f"Lost ({len(c['lost'])}): {', '.join(c['lost']) or 'none'}.",
           f"T0/T1 failures added: {', '.join(c['t0t1_added']) or 'none'}. Mean T2 change: "
           f"{c['mean_T2']['change']:+.6f} (floor {T2_FLOOR}).", "",
           f"Layout over the {w['boards_clean_in_both']} boards clean in both (better = higher side by side, lower "
           "wasted gaps, via spots, area per connection):", "", "| number | n | best | cand |", "|---|---|---|---|"]
    md += [f"| {k} | {c['paired'][k]['n']} | {fmt(c['paired'][k]['A'])} | {fmt(c['paired'][k]['B'])} |"
           for k in LAYOUT]
    md += ["", f"Cand better on: {', '.join(w['layout_better']['cand']) or 'none'}; best better on: "
           f"{', '.join(w['layout_better']['best']) or 'none'}.", "",
           "Each run's clean-board layout beside the designer's (same boards):", "",
           "| run | n | side by side | designer | wasted mm2 | designer | via spots | designer | area/join mm2 | "
           "designer |", "|---|---|---|---|---|---|---|---|---|---|"]
    for name, L in res["beside"].items():
        cells = " | ".join(f"{fmt(L[x]['version'])} | {fmt(L[x]['designer'])}" for x in LAYOUT)
        md.append(f"| {name} | {L['side_by_side']['n']} | {cells} |")
    md += ["", "One run each: a screen, not a line_gain verdict. Rules: scoreboard/tools/e9_screen.py docstring; "
           "rows re-hashed against the table (sha256 in the .json)."]
    return "\n".join(md) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print((__doc__ or "").strip().splitlines()[-2].strip())
        return 2
    table_p, stem, best_run, cand_run = Path(argv[0]), Path(argv[1]), argv[2], argv[3]
    table = json.loads(table_p.read_text())
    man = et.manifest(table["suite"])
    band = {b["id"]: b["band"] for b in man["boards"]}
    problems, runs = [], {}
    for t in table["runs"]:
        if t["run"] not in (best_run, cand_run):
            continue
        rows, sha = pb.read_rows(ROOT / t["dir"])
        if sha != t["rows_sha256"]:
            problems.append(f"{t['run']}: rows sha256 {sha[:12]} != table {t['rows_sha256'][:12]}")
        n_clean = sum(et.is_clean("place", r) for r in rows)
        if n_clean != t["table"]["clean"]:
            problems.append(f"{t['run']}: clean {n_clean} != table {t['table']['clean']}")
        runs[t["run"]] = {"rows": rows, "sha": sha, "tree": t["tree"]}
    for r in (best_run, cand_run):
        if r not in runs:
            problems.append(f"run {r} not in the table")
    c = {} if problems else compare(runs[best_run]["rows"], runs[cand_run]["rows"], band)
    problems += c.get("problems", [])
    res = {"tool": "scoreboard/tools/e9_screen.py", "table": str(table_p), "suite": table["suite"],
           "best": best_run, "cand": cand_run, "ok": not problems, "problems": problems}
    if problems:
        print(json.dumps(res))
        return 1
    res["runs"] = {k: {"rows_sha256": v["sha"], "tree": v["tree"]} for k, v in runs.items()}
    res["compare"] = c
    res["word"] = word(c)
    res["beside"] = {k: pb.beside(v["rows"]) for k, v in runs.items()}
    stem.parent.mkdir(parents=True, exist_ok=True)
    stem.with_suffix(".json").write_text(json.dumps(res, indent=1) + "\n")
    stem.with_suffix(".md").write_text(markdown(res, table["suite"]))
    print(json.dumps({"ok": True, "word": res["word"]["word"], "rule": res["word"]["rule"],
                      "clean": c["clean"], "gained": len(c["gained"]), "lost": len(c["lost"]),
                      "t2_change": c["mean_T2"]["change"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
