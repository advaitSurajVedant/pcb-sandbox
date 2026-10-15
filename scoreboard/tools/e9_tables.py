"""pcb-mrxc step 4: the e9 tables, one per suite (dev-v2-rs, place-v2-rs), one line per scored run.

RULES (written 2026-10-15 before any e9 row was tallied by this tool; a change is a new tool, never an edit):
  board set   the rs suite file's boards (eval/suites/rs/<suite>/<suite>.json). Every board has exactly one row
              (a place board the suite skips for having no free part may have none; it is listed, never counted).
              A missing, extra or repeated row is a problem: no table is written.
  identity    every run reads ok under the e9 guard (scoreboard/tools/e9_tree_rule.py) on its tree: a dev run's
              meta eval_commit, a place run's job commit given with --tree. A dev run's meta evaluator is e9 and its
              suite is the suite. The rows file's sha256 is recorded before anything is tallied.
  clean       dev: tiers.clean_pass is True. place: P0_ok and tiers.clean_pass (eval/place_suite.summarize).
              Per size band from the suite file's band (small <= 120 pads, medium 121-250, large > 250).
  mean T2     the evaluator's own rule (eval/compare.aggregate, eval/place_suite.summarize): sum of T2 with None
              as 0 over all counted boards. Beside it, the mean over the uncensored boards only.
  censored    a row that hit the time cap: dev row status "timeout"; place row router status "timeout" (or placer
              status "timeout"). Listed by name; never clean; reported beside, not removed from, the evaluator's mean.
  errors      counted errors = the sum of T3_drc_errors over rows that have one; rows with none are "unmeasured",
              listed. T3_all summed beside it (e9 counts T3 net of the designer's own errors).
  cap         rows whose flags hold "cap" (a type at kicad-cli's report limit that the scorer could not complete).
  layout      the four layout numbers (detail.layout.version: side_by_side, wasted_mm2, via_spots,
              area_per_join_mm2): means over the CLEAN boards that have them, with the count; beside, never a tier.

Usage: e9_tables.py SUITE OUT_STEM RUN_DIR[::TREE_REV] ...   (RUN_DIR = runs/eval/<run id>/<suite folder>)
       writes OUT_STEM.json and OUT_STEM.md; prints one JSON line (ok, problems, per-run clean totals only).
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
BANDS = ("small", "medium", "large")
LAYOUT = ("side_by_side", "wasted_mm2", "via_spots", "area_per_join_mm2")


def manifest(suite: str, root: Path = ROOT) -> dict:
    return json.loads((root / "eval" / "suites" / "rs" / suite / f"{suite}.json").read_text())


def read_run(run_dir: Path) -> tuple[str, list[dict], dict, str]:
    """(kind, rows, meta, rows sha256): dev = results.jsonl + summary.json meta; place = rows.jsonl + meta.json."""
    if (run_dir / "rows.jsonl").is_file():
        p, kind = run_dir / "rows.jsonl", "place"
        meta = json.loads((run_dir / "meta.json").read_text()) if (run_dir / "meta.json").is_file() else {}
    else:
        p, kind = run_dir / "results.jsonl", "dev"
        s = run_dir / "summary.json"
        meta = json.loads(s.read_text()).get("meta", {}) if s.is_file() else {}
    raw = p.read_bytes()
    rows = [json.loads(ln) for ln in raw.decode().splitlines() if ln.strip()]
    return kind, rows, meta, hashlib.sha256(raw).hexdigest()


def censored(kind: str, r: dict) -> bool:
    if kind == "dev":
        return r.get("status") == "timeout"
    return any((r.get(k) or {}).get("status") == "timeout" for k in ("router", "placer"))


def is_clean(kind: str, r: dict) -> bool:
    t = r.get("tiers") or {}
    return t.get("clean_pass") is True and (kind == "dev" or r.get("P0_ok") is True)


def _mean(xs: list[float]) -> float | None:
    return round(sum(xs) / len(xs), 6) if xs else None


def tally(kind: str, rows: list[dict], man: dict, skipped: list[str] | tuple = ()) -> dict:
    band = {b["id"]: b["band"] for b in man["boards"]}
    want = [b for b in band if b not in skipped]
    seen = [r["board"] for r in rows]
    problems = []
    if sorted(seen) != sorted(set(seen)):
        problems.append(f"repeated rows: {sorted({b for b in seen if seen.count(b) > 1})[:5]}")
    if set(seen) != set(want):
        problems.append(f"missing {sorted(set(want) - set(seen))[:5]} extra {sorted(set(seen) - set(want))[:5]}")
    if problems:
        return {"problems": problems}
    out: dict = {"n": len(rows), "bands": {}, "skipped_no_free_part": sorted(skipped)}
    for b in BANDS:
        rb = [r for r in rows if band[r["board"]] == b]
        out["bands"][b] = {"n": len(rb), "clean": sum(is_clean(kind, r) for r in rb),
                           "mean_T2": _mean([(r["tiers"].get("T2_legal_completion") or 0.0) for r in rb])}
    out["clean"] = sum(v["clean"] for v in out["bands"].values())
    t2 = {r["board"]: (r["tiers"].get("T2_legal_completion") or 0.0) for r in rows}
    cen = sorted(r["board"] for r in rows if censored(kind, r))
    out["mean_T2"] = _mean(list(t2.values()))
    out["mean_T2_uncensored"] = _mean([v for k, v in t2.items() if k not in cen])
    out["censored"] = cen
    out["T2_none"] = sorted(r["board"] for r in rows if r["tiers"].get("T2_legal_completion") is None)
    t3 = [r["tiers"].get("T3_drc_errors") for r in rows]
    out["counted_errors"] = sum(x for x in t3 if x is not None)
    out["T3_unmeasured"] = sorted(r["board"] for r, x in zip(rows, t3) if x is None)
    out["T3_all"] = sum(r["tiers"].get("T3_all") or 0 for r in rows)
    out["cap_flagged"] = sorted(r["board"] for r in rows if "cap" in (r["tiers"].get("flags") or []))
    if kind == "place":
        out["P0_fails"] = sorted(r["board"] for r in rows if r.get("P0_ok") is not True)
    lay = [((r["tiers"].get("detail") or {}).get("layout") or {}).get("version") for r in rows if is_clean(kind, r)]
    lay = [x for x in lay if x]
    out["layout_clean"] = {"n": len(lay), **{k: _mean([x[k] for x in lay if x.get(k) is not None]) for k in LAYOUT}}
    return out


def check_identity(kind: str, meta: dict, suite: str, tree: str | None) -> tuple[str | None, list[str]]:
    probs = []
    if kind == "dev":
        tree = tree or meta.get("eval_commit")
        if meta.get("evaluator") != "e9" or meta.get("suite") != suite:
            probs.append(f"meta evaluator {meta.get('evaluator')} suite {meta.get('suite')}")
    if not tree:
        return None, probs + ["no tree to check (a place run needs ::TREE_REV)"]
    import e9_tree_rule

    v = e9_tree_rule.read(ROOT, tree)
    if not v.get("ok"):
        probs.append(f"tree {tree} fails the e9 guard")
    return tree, probs


def fmt(x, nd=4):
    return "-" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))


def markdown(suite: str, runs: list[dict], man: dict) -> str:
    nb = man["bands"]
    head = (f"# e9 table, {suite} (clean boards per size band; small/medium/large = {nb['small']}/{nb['medium']}/"
            f"{nb['large']} boards)\n\n| run | clean small | clean medium | clean large | clean | mean T2 | mean T2 "
            f"uncensored | counted errors | T3_all | censored | T2 none | cap |\n|" + "---|" * 12 + "\n")
    lines = []
    for r in runs:
        t, b = r["table"], r["table"]["bands"]
        lines.append(f"| {r['run']} | {b['small']['clean']} | {b['medium']['clean']} | {b['large']['clean']} | "
                     f"{t['clean']} of {t['n']} | {fmt(t['mean_T2'])} | {fmt(t['mean_T2_uncensored'])} | "
                     f"{t['counted_errors']} | {t['T3_all']} | {len(t['censored'])} | {len(t['T2_none'])} | "
                     f"{len(t['cap_flagged'])} |")
    lay = ["", "Layout numbers on the clean boards (means; beside the clean count, never a tier):", "",
           "| run | n | side_by_side | wasted_mm2 | via_spots | area_per_join_mm2 |", "|---|---|---|---|---|---|"]
    for r in runs:
        lc = r["table"]["layout_clean"]
        lay.append(f"| {r['run']} | {lc['n']} | " + " | ".join(fmt(lc[k]) for k in LAYOUT) + " |")
    foot = ["", "Rules: scoreboard/tools/e9_tables.py docstring. Rows sha256 and trees: the .json beside this file."]
    return head + "\n".join(lines + lay + foot) + "\n"


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print((__doc__ or "").split("Usage:")[-1].strip())
        return 2
    suite, stem, specs = argv[0], Path(argv[1]), argv[2:]
    man = manifest(suite)
    runs, problems = [], []
    for spec in specs:
        d, _, tree = spec.partition("::")  # run ids hold "@", so the tree rides after "::"
        run_dir = (ROOT / d) if not Path(d).is_absolute() else Path(d)
        kind, rows, meta, sha = read_run(run_dir)
        tree, probs = check_identity(kind, meta, suite, tree or None)
        skipped = []
        if kind == "place":
            s = run_dir / "summary.json"
            skipped = json.loads(s.read_text()).get("skipped_no_free_part", []) if s.is_file() else []
        t = tally(kind, rows, man, skipped) if not probs else {}
        probs += t.get("problems", [])
        problems += [f"{d}: {p}" for p in probs]
        runs.append({"run": run_dir.parent.name, "dir": d, "kind": kind, "rows_sha256": sha, "tree": tree,
                     "guard": "scoreboard/tools/e9_tree_rule.py", "table": t})
    res = {"ok": not problems, "problems": problems,
           "clean": {r["run"]: r["table"].get("clean") for r in runs}}
    if not problems:
        stem.parent.mkdir(parents=True, exist_ok=True)
        stem.with_suffix(".json").write_text(json.dumps({"suite": suite, "tool": "scoreboard/tools/e9_tables.py",
                                                         "runs": runs}, indent=1))
        stem.with_suffix(".md").write_text(markdown(suite, runs, man))
    print(json.dumps(res))
    return 0 if not problems else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
