"""Informational per-family split of a suite run (pcb-lx6; RFC 2026-10-07-evaluator-e2-dev-suite Q1).

Not a decision input: PROTOCOL §6 decides on the whole suite. This only shows how much of a dev-v1 aggregate
comes from the planted synthetic family (synth-*) and how much from the GitHub boards (github:*), using
eval.compare.aggregate on each subset (same definitions as the suite totals: seed-averaged, unmeasured T2 = 0).

Usage: uv run python scoreboard/tools/family_split.py <summary.json> [--manifest eval/suites/dev.json] [--out F]
  default --out: scoreboard/baselines/<candidate>-<suite_version>.split.json
Prints one JSON line (groups: n, mean_T2, clean_pass_rate, T0_failures, total_T1, mean_T3).
"""
import argparse
import json
import sys
from pathlib import Path

MAIN = Path(__file__).resolve().parents[2]
KEYS = ("n", "mean_T2", "clean_pass_rate", "T0_failures", "total_T1", "T1_unmeasured", "mean_T3", "T3_unmeasured")


def group_of(family: str) -> str:
    return "synth" if family.startswith("synth") else "github" if family.startswith("github:") else "other"


def split(summary: dict, manifest: dict) -> dict:
    sys.path.insert(0, str(MAIN))
    from eval import compare

    fam = {b["id"]: b.get("family", "?") for b in manifest["boards"]}
    rows = summary["rows"]
    missing = sorted({r["board"] for r in rows} - set(fam))
    groups, families = {}, {}
    for r in rows:
        groups.setdefault(group_of(fam.get(r["board"], "?")), []).append(r)
        families.setdefault(fam.get(r["board"], "?"), []).append(r)

    def agg(rs):
        a = compare.aggregate(rs)
        return {k: (round(a[k], 4) if isinstance(a[k], float) else a[k]) for k in KEYS}

    m = summary["meta"]
    return {"informational": "not a decision input (PROTOCOL §6 uses the whole suite); RFC e2 Q1 split",
            "candidate": m["candidate"], "suite_version": m.get("suite_version"), "evaluator": m["evaluator"],
            "eval_commit": m["eval_commit"], "total": agg(rows),
            "groups": {g: agg(rs) for g, rs in sorted(groups.items())},
            "families": {f: agg(rs) for f, rs in sorted(families.items())},
            "boards_not_in_manifest": missing}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("summary")
    ap.add_argument("--manifest", default=str(MAIN / "eval/suites/dev.json"))
    ap.add_argument("--out")
    a = ap.parse_args()
    s = json.loads(Path(a.summary).read_text())
    res = split(s, json.loads(Path(a.manifest).read_text()))
    out = Path(a.out) if a.out else MAIN / "scoreboard/baselines" / f"{res['candidate']}-{res['suite_version']}.split.json"
    out.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({"out": str(out.relative_to(MAIN)) if out.is_relative_to(MAIN) else str(out),
                      "total": res["total"], "groups": res["groups"]}))
