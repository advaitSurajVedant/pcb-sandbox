#!/usr/bin/env python3
"""token_report: where did the tokens go? Summarizes registry/tokens.jsonl (written by tools/cycle.py).

usage: python3 tools/token_report.py [--days N] [--by role|step|day] [--top K]
Covers unattended runs only. For interactive sessions use /usage in Claude Code, or
`npx ccusage@latest daily` for everything on this machine.
"""
import argparse
import datetime as dt
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "registry/tokens.jsonl"


def k(n):
    n = n or 0
    return f"{n / 1e6:.1f}M" if n >= 1e6 else f"{n / 1e3:.0f}k" if n >= 1e3 else str(int(n))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=float, default=7)
    ap.add_argument("--by", choices=["role", "step", "day"], default="role")
    ap.add_argument("--top", type=int, default=5)
    ap.add_argument("--include-dry", action="store_true")
    a = ap.parse_args(argv)
    if not LOG.exists():
        print("no registry/tokens.jsonl yet (run tools/cycle.py)")
        return 0
    since = dt.datetime.now() - dt.timedelta(days=a.days)
    rows = []
    for line in LOG.read_text().splitlines():
        try:
            r = json.loads(line)
        except json.JSONDecodeError:
            continue
        if r.get("dry_run") and not a.include_dry:
            continue
        if dt.datetime.fromisoformat(r["ts"]) >= since:
            rows.append(r)
    if not rows:
        print(f"no runs in the last {a.days:g} day(s)")
        return 0
    groups = defaultdict(list)
    for r in rows:
        key = r["ts"][:10] if a.by == "day" else r.get(a.by, "?")
        groups[key].append(r)
    errors = sum(r.get("is_error", False) for r in rows)
    limited = sum(r.get("limited", False) for r in rows)
    print(f"token use, last {a.days:g} day(s): {len(rows)} runs, {errors} errors, {limited} limited ({LOG.relative_to(ROOT)})")
    print(f"{a.by:<12}{'runs':>5}{'turns':>7}{'input':>8}{'output':>8}{'cache_rd':>10}{'cache_wr':>10}{'$list':>8}")
    tot = defaultdict(float)
    for key in sorted(groups):
        g = groups[key]
        s = {f: sum((r.get("tokens") or {}).get(f, 0) for r in g) for f in ("input", "output", "cache_read", "cache_write")}
        turns = sum(r.get("turns") or 0 for r in g)
        cost = sum(r.get("cost_usd_list_price") or 0 for r in g)
        print(f"{key:<12}{len(g):>5}{turns:>7}{k(s['input']):>8}{k(s['output']):>8}{k(s['cache_read']):>10}"
              f"{k(s['cache_write']):>10}{cost:>8.2f}")
        for f, v in s.items():
            tot[f] += v
        tot["turns"] += turns
        tot["cost"] += cost
    print(f"{'total':<12}{len(rows):>5}{int(tot['turns']):>7}{k(tot['input']):>8}{k(tot['output']):>8}"
          f"{k(tot['cache_read']):>10}{k(tot['cache_write']):>10}{tot['cost']:>8.2f}")
    print(f"top {a.top} runs by list-price estimate (not a bill on Max; a proxy for plan usage):")
    for r in sorted(rows, key=lambda r: -(r.get("cost_usd_list_price") or 0))[:a.top]:
        print(f"  {r['ts'][:16]} {r.get('step', '?'):<12} ${r.get('cost_usd_list_price') or 0:.2f} "
              f"turns={r.get('turns')} files={r.get('files_changed')} {str(r.get('summary', ''))[:70]!r}")
    hints = []
    for role in sorted({r.get("role") for r in rows}):
        rr = [r for r in rows if r.get("role") == role]
        capped = sum(r.get("subtype") in ("error_max_turns", "error_max_budget_usd") for r in rr)
        if capped >= 2:
            hints.append(f"{role}: {capped} runs hit the turn/budget cap: split tasks, or script the procedure "
                         f"they keep re-deriving (playbook)")
        idle = sum((r.get("files_changed") or 0) == 0 and not r.get("is_error") for r in rr)
        if len(rr) >= 4 and idle / len(rr) > 0.5:
            hints.append(f"{role}: {idle}/{len(rr)} runs changed no files: check the plan gives it ready tasks")
    if hints:
        print("hints:")
        for h in hints:
            print("  - " + h)
    return 0


if __name__ == "__main__":
    sys.exit(main())
