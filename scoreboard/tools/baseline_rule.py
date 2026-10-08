"""Keep or replace the unversioned published baseline scoreboard/baselines/<id>-<sv>.json (pcb-r6i).

Every scored version keeps its own copy, scoreboard/baselines/<id>-v<N>-<sv>.json. The unversioned file holds the
best countable run of that id on that suite, not the latest. A new run replaces it only when:
  1. there is no incumbent, or
  2. the new run is countable (status == evaluator) and the incumbent is not, or
  3. both are countable but not comparable (eval.compare.decide mismatch: evaluator, suite, budget, ...): the new
     evaluator's run supersedes, or
  4. the PROTOCOL §6 decision of new against incumbent is not "reject", and the new run beats the incumbent on the
     suite aggregate, lexicographically: T0_failures fewer, T1 unmeasured fewer, total_T1 fewer, mean_T2 higher by
     more than T2_NOISE (smaller gains are noise), clean_pass_rate higher, T3 unmeasured fewer, mean_T3 lower.
A tie keeps the incumbent. A non-countable run never replaces a countable one; a reject never replaces anything.

Usage (the release eval/ is imported from --eval-root, as report_candidate.py does):
  uv run python scoreboard/tools/baseline_rule.py --new <versioned.json> --old <unversioned.json> \
      [--eval-root runs/wt/e1] [--evaluator e1]
Prints one JSON line: {"action": "replace" | "keep", "reason", "decision", "aggregate_new", "aggregate_old"}.
"""
import argparse
import json
import sys
from pathlib import Path

MAIN = Path(__file__).resolve().parents[2]
T2_NOISE = 0.01  # mean T2 gain that counts (lead rule, pcb-4my); smaller is run-to-run noise


def lex_order(an, ao):
    """(sign, tier): +1 if aggregate an beats ao, -1 if worse, 0 tie; tier names the deciding field."""
    def lower(x, y):  # None (unmeasured) ranks worst
        if x is None or y is None:
            return 0 if x is None and y is None else (-1 if x is None else 1)
        return (x < y) - (x > y)
    t2n, t2o = an.get("mean_T2") or 0.0, ao.get("mean_T2") or 0.0
    steps = [("T0_failures", lower(an["T0_failures"], ao["T0_failures"])),
             ("T1_unmeasured", lower(an.get("T1_unmeasured", 0), ao.get("T1_unmeasured", 0))),
             ("total_T1", lower(an["total_T1"], ao["total_T1"])),
             ("mean_T2", 0 if abs(t2n - t2o) <= T2_NOISE else (1 if t2n > t2o else -1)),
             ("clean_pass_rate", lower(-(an["clean_pass_rate"] or 0.0), -(ao["clean_pass_rate"] or 0.0))),
             ("T3_unmeasured", lower(an.get("T3_unmeasured", 0), ao.get("T3_unmeasured", 0))),
             ("mean_T3", lower(an.get("mean_T3"), ao.get("mean_T3")))]
    for tier, s in steps:
        if s:
            return s, tier
    return 0, None


def rule(new, old, compare, evaluator):
    """new/old: published baseline dicts (eval.baselines.publish); compare: the release eval.compare module."""
    an = compare.aggregate(new["boards"])
    out = {"aggregate_new": an, "aggregate_old": None, "decision": None}
    if old is None:
        return out | {"action": "replace", "reason": "no incumbent"}
    ao = compare.aggregate(old["boards"])
    out["aggregate_old"] = ao
    cn, co = new.get("status") == evaluator, old.get("status") == evaluator
    if not cn:
        return out | ({"action": "keep", "reason": f"new run not countable (status {new.get('status')})"} if co else
                      {"action": "keep", "reason": "neither run countable; incumbent kept"})
    if not co:
        return out | {"action": "replace", "reason": f"incumbent not countable (status {old.get('status')})"}
    role = new["meta"].get("suite_role") or new["meta"].get("suite")
    d = compare.decide(new["boards"], old["boards"], new["meta"], old["meta"], role)
    out["decision"] = {k: d[k] for k in ("decision", "reason", "wins", "losses", "ties", "regressed_boards",
                                         "mismatch")}
    if d["mismatch"]:
        return out | {"action": "replace", "reason": f"incumbent not comparable ({d['mismatch']} differ)"}
    if d["decision"] == "reject":
        return out | {"action": "keep", "reason": f"reject against the incumbent: {d['reason']}"}
    s, tier = lex_order(an, ao)
    if s > 0:
        return out | {"action": "replace", "reason": f"beats the incumbent on {tier}"}
    if s < 0:
        return out | {"action": "keep", "reason": f"worse than the incumbent on {tier}"}
    return out | {"action": "keep", "reason": f"ties the incumbent (mean T2 within {T2_NOISE}); incumbent kept"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    ap.add_argument("--new", required=True, help="new run's published baseline json")
    ap.add_argument("--old", required=True, help="unversioned baseline json (may be missing)")
    ap.add_argument("--eval-root", default=".", help="tree whose eval/ is imported (the release worktree)")
    ap.add_argument("--evaluator", help="countable status (default: <eval-root>/eval/VERSION)")
    a = ap.parse_args(argv)
    root = (MAIN / a.eval_root).resolve()
    sys.path.insert(0, str(root))
    from eval import compare  # noqa: E402
    ev = a.evaluator or (root / "eval/VERSION").read_text().strip()
    old_p = MAIN / a.old
    new = json.loads((MAIN / a.new).read_text())
    old = json.loads(old_p.read_text()) if old_p.exists() else None
    r = rule(new, old, compare, ev)
    print(json.dumps({"action": r["action"], "reason": r["reason"], "evaluator": ev, "decision": r["decision"],
                      "aggregate_new": r["aggregate_new"], "aggregate_old": r["aggregate_old"]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
