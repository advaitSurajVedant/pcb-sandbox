"""Compare candidate A with champion B on one suite (eval/PROTOCOL.md §5-6). Standard library only.

Input: per-(board, seed) tier rows as written by eval/run_suite.py (results.jsonl), plus each run's meta.
1. board_value(): seeds are averaged per board before anything else. T0 holds only if it holds on every seed;
   a `copy` or `error` flag on any seed makes T0 false (copying a reference is not routing). A None (error) on
   any seed makes that tier None for the board, which ranks below every real value.
2. compare_board(): lexicographic, from A's side: T0 (true beats false), T1 fewer, T2 higher by more than
   T2_TOL, T3 fewer, T4 fewer (when both are measured), T5 wl_ratio then vias lower by more than T5_REL_TOL
   (relative to the larger value), runtime lower by more than RUNTIME_REL_TOL; else tie.
3. bootstrap(): paired over boards, N_BOOT resamples with random.Random(SEED), percentile interval.
   Paired differences A - B of: clean-pass rate (per board, over seeds), T2 (None = 0.0), T3 (boards where
   both are measured; n reported).
4. decide(): promote / reject / inconclusive with the reason for every gate condition (PROTOCOL §6).
   Comparison release g1: the clean-pass half of condition 2 reads the interval over B's steady boards only
   (`clean_pass_steady`); a board whose clean flag differs between B's rows is left out of that half and
   named in `clean_left_out`. T2, T3, conditions 1, 3, 4, 5 and the reject test still count every board.

CLI: python3 -m eval.compare <A summary.json> <B summary.json>   (summary files from eval/run_suite.py)
"""
from __future__ import annotations

import json
import math
import random
import statistics
from pathlib import Path

T2_TOL = 0.005
T5_REL_TOL = 0.02
RUNTIME_REL_TOL = 0.10
GATE_EPS = 0.005
GATE = "g1"  # comparison release (eval/RELEASES): condition 2's clean half over B's steady boards
N_BOOT = 10_000
SEED = 0
CONF = 0.95
TIERS = ("T0", "T1", "T2", "T3", "T4", "T5_wl_ratio", "T5_vias", "T5_runtime_s")
_KEYS = {"T1": "T1_shorts", "T2": "T2_legal_completion", "T3": "T3_drc_errors", "T4": "T4_constraint_violations",
         "T5_wl_ratio": "T5_wl_ratio", "T5_vias": "T5_vias", "T5_runtime_s": "T5_runtime_s"}


def _mean_or_none(vals):
    return None if any(v is None for v in vals) else sum(vals) / len(vals)


def board_value(rows: list[dict]) -> dict:
    """One board's tier values averaged over its seeds (rows = metrics.tiers results, one per seed)."""
    if not rows:
        raise ValueError("no rows for board")
    bad = [r for r in rows if r.get("T0_integrity_ok") is not True or {"copy", "error"} & set(r.get("flags", []))]
    out = {"T0": not bad, "seeds": len(rows)}
    for k, src in _KEYS.items():
        out[k] = _mean_or_none([r.get(src) for r in rows])
    out["clean"] = sum(bool(r.get("clean_pass")) and "copy" not in r.get("flags", []) for r in rows) / len(rows)
    out["flags"] = sorted({f for r in rows for f in r.get("flags", [])})
    return out


def _lower_better(a, b, rel_tol=0.0):
    """+1 if a is better (lower), -1 if worse, 0 if tied; None is worst; rel_tol relative to max(|a|, |b|)."""
    if a is None and b is None:
        return 0
    if a is None:
        return -1
    if b is None:
        return 1
    if abs(a - b) <= rel_tol * max(abs(a), abs(b)) or a == b:
        return 0
    return 1 if a < b else -1


def compare_board(a: dict, b: dict) -> tuple[str, str | None]:
    """('win' | 'loss' | 'tie', deciding tier) for A against B on one board (board_value dicts)."""
    steps = [("T0", (a["T0"] > b["T0"]) - (a["T0"] < b["T0"])),
             ("T1", _lower_better(a["T1"], b["T1"]))]
    t2a, t2b = a["T2"], b["T2"]
    if t2a is None or t2b is None:
        s2 = _lower_better(None if t2a is None else -t2a, None if t2b is None else -t2b)
    else:
        s2 = 0 if abs(t2a - t2b) <= T2_TOL else (1 if t2a > t2b else -1)
    steps += [("T2", s2), ("T3", _lower_better(a["T3"], b["T3"]))]
    if a["T4"] is not None or b["T4"] is not None:
        steps.append(("T4", _lower_better(a["T4"], b["T4"])))
    steps += [("T5_wl_ratio", _lower_better(a["T5_wl_ratio"], b["T5_wl_ratio"], T5_REL_TOL)),
              ("T5_vias", _lower_better(a["T5_vias"], b["T5_vias"], T5_REL_TOL)),
              ("T5_runtime_s", _lower_better(a["T5_runtime_s"], b["T5_runtime_s"], RUNTIME_REL_TOL))]
    for tier, s in steps:
        if s:
            return ("win" if s > 0 else "loss"), tier
    return "tie", None


def bootstrap(diffs: list[float], n_boot: int = N_BOOT, seed: int = SEED, conf: float = CONF) -> dict:
    """Mean of paired differences with a percentile bootstrap interval (resampling boards)."""
    m = len(diffs)
    if m == 0:
        return {"n": 0, "mean": None, "lo": None, "hi": None}
    rng = random.Random(seed)
    means = sorted(sum(rng.choices(diffs, k=m)) / m for _ in range(n_boot))
    a = (1 - conf) / 2
    lo = means[max(0, math.floor(a * n_boot))]
    hi = means[min(n_boot - 1, math.ceil((1 - a) * n_boot) - 1)]
    return {"n": m, "mean": sum(diffs) / m, "lo": lo, "hi": hi}


def group_rows(rows: list[dict]) -> dict[str, list[dict]]:
    out: dict[str, list[dict]] = {}
    for r in rows:
        out.setdefault(r["board"], []).append(r["tiers"] if "tiers" in r else r)
    return out


def aggregate(rows: list[dict]) -> dict:
    """Suite aggregate over boards (seed-averaged), PROTOCOL §7."""
    bv = [board_value(rs) for rs in group_rows(rows).values()]
    n = len(bv)
    wl = [v["T5_wl_ratio"] for v in bv if v["T5_wl_ratio"] is not None]
    t3 = [v["T3"] for v in bv if v["T3"] is not None]
    return {"n": n,
            "clean_pass_rate": sum(v["clean"] for v in bv) / n if n else None,
            "mean_T2": sum(v["T2"] or 0.0 for v in bv) / n if n else None,
            "total_T1": sum(v["T1"] for v in bv if v["T1"] is not None),
            "T1_unmeasured": sum(v["T1"] is None for v in bv),
            "T0_failures": sum(not v["T0"] for v in bv),
            "mean_T3": sum(t3) / len(t3) if t3 else None, "T3_unmeasured": n - len(t3),
            "median_wl_ratio": statistics.median(wl) if wl else None,
            "total_vias": sum(v["T5_vias"] for v in bv if v["T5_vias"] is not None)}


_SAME = ("evaluator", "suite", "suite_sha256", "budget", "hardware", "kicad_version")


def decide(rows_a: list[dict], rows_b: list[dict], meta_a: dict, meta_b: dict, suite_role: str,
           regression: dict[str, float] | None = None) -> dict:
    """PROTOCOL §6 decision for candidate A against champion B on one suite.

    suite_role: "dev" may promote; any other suite (smoke) may only reject or be inconclusive.
    regression: optional {board: B's clean-pass rate} from earlier champion reports (regression suite).
    """
    ga, gb = group_rows(rows_a), group_rows(rows_b)
    if set(ga) != set(gb):
        raise ValueError(f"board sets differ: only A {sorted(set(ga) - set(gb))[:5]}, "
                         f"only B {sorted(set(gb) - set(ga))[:5]}")
    boards = sorted(ga)
    va = {k: board_value(ga[k]) for k in boards}
    vb = {k: board_value(gb[k]) for k in boards}
    per_board, wlt, by_tier = [], {"win": 0, "loss": 0, "tie": 0}, {}
    tied_t0_t3 = True
    for k in boards:
        res, tier = compare_board(va[k], vb[k])
        wlt[res] += 1
        if tier:
            by_tier.setdefault(tier, {"win": 0, "loss": 0})[res] += 1
        if tier in ("T0", "T1", "T2", "T3"):
            tied_t0_t3 = False
        per_board.append({"board": k, "result": res, "tier": tier, "A_clean": va[k]["clean"],
                          "B_clean": vb[k]["clean"], "A_T2": va[k]["T2"], "B_T2": vb[k]["T2"]})
    # g1: a board clean in some of B's rows and not in others (0 < share < 1) is left out of condition 2's
    # clean half, and only there. With one row a board in B no board can flip, so none is left out.
    flips = [k for k in boards if 0.0 < vb[k]["clean"] < 1.0]
    boot = {"clean_pass": bootstrap([va[k]["clean"] - vb[k]["clean"] for k in boards]),
            "clean_pass_steady": bootstrap([va[k]["clean"] - vb[k]["clean"] for k in boards
                                            if k not in flips]),
            "T2": bootstrap([(va[k]["T2"] or 0.0) - (vb[k]["T2"] or 0.0) for k in boards]),
            "T3": bootstrap([va[k]["T3"] - vb[k]["T3"] for k in boards
                             if va[k]["T3"] is not None and vb[k]["T3"] is not None])}
    reg = dict(regression or {})
    reg.update({k: vb[k]["clean"] for k in boards if vb[k]["clean"] == 1.0})
    regressed = sorted(k for k, c in reg.items() if c == 1.0 and k in va and va[k]["clean"] < 1.0)
    reg_missing = sorted(k for k, c in reg.items() if c == 1.0 and k not in va)
    mismatch = [f for f in _SAME if meta_a.get(f) != meta_b.get(f)]
    bc, b2, b3, bs = boot["clean_pass"], boot["T2"], boot["T3"], boot["clean_pass_steady"]
    better = bool((b2["lo"] is not None and b2["lo"] > 0) or (bc["lo"] is not None and bc["lo"] > 0)
                  or (b3["hi"] is not None and b3["hi"] < 0))
    # ADR-0006 (option A): A loses no board on T0..T3 and wins at least one board on T0..T3.
    t03 = [by_tier.get(t, {"win": 0, "loss": 0}) for t in ("T0", "T1", "T2", "T3")]
    dominates = sum(t["loss"] for t in t03) == 0 and sum(t["win"] for t in t03) >= 1
    cond = {
        "1_integrity_and_no_shorts": all(va[k]["T0"] and va[k]["T1"] == 0 for k in boards),
        "2_not_worse": bool(b2["lo"] is not None and b2["lo"] >= -GATE_EPS
                            and bs["lo"] is not None and bs["lo"] >= -GATE_EPS),
        "3_improves": better or dominates or (tied_t0_t3 and wlt["win"] > wlt["loss"]),
        "4_no_regression": not regressed and not reg_missing,
        "5_same_conditions": not mismatch,
    }
    worse = bool((bc["hi"] is not None and bc["hi"] < 0) or (b2["hi"] is not None and b2["hi"] < 0)
                 or (b3["lo"] is not None and b3["lo"] > 0 and not better))
    if not cond["5_same_conditions"]:
        decision, reason = "inconclusive", f"not comparable: {mismatch} differ"
    elif all(cond.values()) and suite_role == "dev":
        decision, reason = "promote", "all gate conditions hold on the dev suite"
    elif not cond["1_integrity_and_no_shorts"] or not cond["4_no_regression"] or worse:
        failed = [c for c in ("1_integrity_and_no_shorts", "4_no_regression") if not cond[c]]
        decision, reason = "reject", ("failed " + ", ".join(failed)) if failed else "A significantly worse on T0..T3"
    elif all(cond.values()):
        decision, reason = "inconclusive", f"gate holds on {suite_role}; promotion needs the dev suite"
    else:
        decision, reason = "inconclusive", "failed " + ", ".join(c for c, ok in cond.items() if not ok)
    return {"champion": meta_b.get("candidate"), "candidate": meta_a.get("candidate"), "suite_role": suite_role,
            "wins": wlt["win"], "losses": wlt["loss"], "ties": wlt["tie"], "per_tier": by_tier,
            "bootstrap": boot, "conditions": cond, "dominates_t0_t3": dominates, "regressed_boards": regressed + reg_missing,
            "mismatch": mismatch, "decision": decision, "reason": reason, "clean_left_out": flips,
            "per_board": per_board,
            "params": {"T2_TOL": T2_TOL, "T5_REL_TOL": T5_REL_TOL, "RUNTIME_REL_TOL": RUNTIME_REL_TOL,
                       "GATE_EPS": GATE_EPS, "N_BOOT": N_BOOT, "SEED": SEED, "CONF": CONF, "GATE": GATE}}


if __name__ == "__main__":
    import sys

    A, B = (json.loads(Path(p).read_text()) for p in sys.argv[1:3])
    d = decide(A["rows"], B["rows"], A["meta"], B["meta"], A["meta"].get("suite_role", "smoke"))
    print(json.dumps({k: v for k, v in d.items() if k != "per_board"}))
