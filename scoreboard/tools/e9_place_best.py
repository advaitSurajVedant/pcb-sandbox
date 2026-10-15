"""pcb-mrxc step 4b: the placement line's best on place-v2 under e9 (the lead's Best rule, PLAN c20261015-144836),
and the four layout numbers beside the designer's for every run of the place table.

RULES (written 2026-10-15 16:20, before run 3 (joint-search-v2) had a row and before this tool read any row;
a change is a new tool, never an edit):
  input      the place table JSON written by scoreboard/tools/e9_tables.py (its runs, dirs, rows sha256, clean
             totals). Every run's rows file is read again and its sha256 must equal the table's; else a problem
             and no word is written.
  clean      the table's own flag (e9_tables.is_clean: P0_ok and tiers.clean_pass), recomputed from the rows; the
             recomputed total must equal the table's total.
  beside     per run, over that run's clean boards: the mean of each layout number of the version
             (tiers.detail.layout.version) and of the designer (tiers.detail.layout.designer) over the boards that
             have both, with the count. A None value leaves that board out of that number only.
  best       between run A (placement-v4) and run B (joint-search-v2), in order:
             1. more clean boards (the table's totals) wins;
             2. equal: the four layout numbers, each side's mean over the boards clean in BOTH runs (the same
                boards, so the means compare), rounded to 6 places. Better = higher side_by_side, lower
                wasted_mm2, lower via_spots, lower area_per_join_mm2. A side better on at least 2 and worse on
                none wins. No board clean in both = no layout word;
             3. still equal: A (placement-v4), the lead's default.
             The word names the winner and the step that decided it.
  scope      informational for nothing: this is the Referee's table word. No promotion, no line_gain verdict
             (one run each; the screen of the line's next versions is pcb-u99l's).

Usage: e9_place_best.py TABLE_JSON OUT_STEM RUN_A RUN_B      (RUN_x = the run id as named in the table)
       writes OUT_STEM.json and OUT_STEM.md; prints one JSON line.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LAYOUT = ("side_by_side", "wasted_mm2", "via_spots", "area_per_join_mm2")
HIGHER_BETTER = {"side_by_side"}


def is_clean(r: dict) -> bool:
    return (r.get("tiers") or {}).get("clean_pass") is True and r.get("P0_ok") is True


def layout_of(r: dict) -> dict:
    return ((r.get("tiers") or {}).get("detail") or {}).get("layout") or {}


def _mean(xs: list[float]) -> float | None:
    return round(sum(xs) / len(xs), 6) if xs else None


def beside(rows: list[dict]) -> dict:
    """Version and designer means of each layout number over the clean boards that have both values."""
    out = {}
    clean = [r for r in rows if is_clean(r)]
    for k in LAYOUT:
        pairs = [(layout_of(r).get("version") or {}).get(k) for r in clean], \
                [(layout_of(r).get("designer") or {}).get(k) for r in clean]
        both = [(v, d) for v, d in zip(*pairs) if v is not None and d is not None]
        out[k] = {"n": len(both), "version": _mean([v for v, _ in both]), "designer": _mean([d for _, d in both])}
    return out


def paired_layout(rows_a: list[dict], rows_b: list[dict]) -> dict:
    """Each side's mean of each number over the boards clean in both runs (a None on either side drops it)."""
    a = {r["board"]: r for r in rows_a if is_clean(r)}
    b = {r["board"]: r for r in rows_b if is_clean(r)}
    common = sorted(set(a) & set(b))
    out: dict = {"boards": common}
    for k in LAYOUT:
        xs = [((layout_of(a[x]).get("version") or {}).get(k), (layout_of(b[x]).get("version") or {}).get(k))
              for x in common]
        xs = [(u, v) for u, v in xs if u is not None and v is not None]
        out[k] = {"n": len(xs), "A": _mean([u for u, _ in xs]), "B": _mean([v for _, v in xs])}
    return out


def best(clean_a: int, clean_b: int, paired: dict, name_a: str, name_b: str) -> dict:
    if clean_a != clean_b:
        win = name_a if clean_a > clean_b else name_b
        return {"best": win, "rule": f"1 clean boards {clean_a} vs {clean_b}"}
    if paired["boards"]:
        better = {"A": [], "B": []}
        for k in LAYOUT:
            u, v = paired[k]["A"], paired[k]["B"]
            if u is None or v is None or u == v:
                continue
            a_wins = (u > v) if k in HIGHER_BETTER else (u < v)
            better["A" if a_wins else "B"].append(k)
        for s, other, name in (("A", "B", name_a), ("B", "A", name_b)):
            if len(better[s]) >= 2 and not better[other]:
                return {"best": name, "rule": f"2 equal clean boards ({clean_a}); layout better on "
                        f"{', '.join(better[s])}, worse on none, over {len(paired['boards'])} boards clean in both",
                        "layout_better": better}
        return {"best": name_a, "rule": f"3 equal clean boards ({clean_a}), layout undecided "
                f"(A better {better['A']}, B better {better['B']}); default {name_a}", "layout_better": better}
    return {"best": name_a, "rule": f"3 equal clean boards ({clean_a}), no board clean in both; default {name_a}"}


def read_rows(d: Path) -> tuple[list[dict], str]:
    raw = (d / "rows.jsonl").read_bytes()
    return [json.loads(x) for x in raw.decode().splitlines() if x.strip()], hashlib.sha256(raw).hexdigest()


def fmt(x) -> str:
    return "-" if x is None else f"{x:.4f}"


def main(argv: list[str]) -> int:
    if len(argv) != 4:
        print((__doc__ or "").strip().splitlines()[-3])
        return 2
    table_p, stem, run_a, run_b = Path(argv[0]), Path(argv[1]), argv[2], argv[3]
    table = json.loads(table_p.read_text())
    problems, runs = [], {}
    for t in table["runs"]:
        rows, sha = read_rows(ROOT / t["dir"])
        if sha != t["rows_sha256"]:
            problems.append(f"{t['run']}: rows sha256 {sha[:12]} != table {t['rows_sha256'][:12]}")
        n_clean = sum(is_clean(r) for r in rows)
        if n_clean != t["table"]["clean"]:
            problems.append(f"{t['run']}: clean {n_clean} != table {t['table']['clean']}")
        runs[t["run"]] = {"rows": rows, "sha": sha, "clean": n_clean,
                          "bands": {b: v["clean"] for b, v in t["table"]["bands"].items()}}
    for r in (run_a, run_b):
        if r not in runs:
            problems.append(f"run {r} not in the table")
    res = {"tool": "scoreboard/tools/e9_place_best.py", "table": str(table_p), "ok": not problems,
           "problems": problems}
    if problems:
        print(json.dumps(res))
        return 1
    res["beside"] = {k: {"clean": v["clean"], "bands": v["bands"], "rows_sha256": v["sha"],
                         "layout": beside(v["rows"])} for k, v in runs.items()}
    paired = paired_layout(runs[run_a]["rows"], runs[run_b]["rows"])
    res["paired"] = {"A": run_a, "B": run_b, **paired}
    res["word"] = best(runs[run_a]["clean"], runs[run_b]["clean"], paired, run_a, run_b)
    stem.with_suffix(".json").write_text(json.dumps(res, indent=1) + "\n")
    md = [f"# Placement line's best on {table.get('suite')} under e9 (Best rule, one run each)", "",
          f"Best: **{res['word']['best']}** (rule {res['word']['rule']}).", "",
          "Layout numbers over each run's clean boards, the version's beside the designer's (same boards):", "",
          "| run | clean (s/m/l) | n | side by side | designer | wasted mm2 | designer | via spots | designer "
          "| area/join mm2 | designer |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, v in res["beside"].items():
        L = v["layout"]
        b = v["bands"]
        cells = " | ".join(f"{fmt(L[x]['version'])} | {fmt(L[x]['designer'])}" for x in LAYOUT)
        md.append(f"| {k} | {v['clean']} ({b.get('small')}/{b.get('medium')}/{b.get('large')}) | "
                  f"{L['side_by_side']['n']} | {cells} |")
    md += ["", f"Paired over the {len(paired['boards'])} boards clean in both {run_a} (A) and {run_b} (B):", "",
           "| number | n | A | B |", "|---|---|---|---|"]
    md += [f"| {k} | {paired[k]['n']} | {fmt(paired[k]['A'])} | {fmt(paired[k]['B'])} |" for k in LAYOUT]
    md += ["", "Better = higher side by side, lower wasted gaps, via spots and area per connection. Rules: the "
           "tool's docstring. Rows re-hashed against the table."]
    stem.with_suffix(".md").write_text("\n".join(md) + "\n")
    print(json.dumps({"ok": True, "word": res["word"], "clean": {k: v["clean"] for k, v in runs.items()}}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
