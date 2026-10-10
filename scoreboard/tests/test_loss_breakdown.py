"""scoreboard/tools/loss_breakdown.py (pcb-nig): the per-row classes and the time_cap rule, on made-up rows.
No stored run is opened here."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import loss_breakdown as lb  # noqa: E402


def row(lost, fr, leg=0, starved=0, evald=0, remaining=200.0, total=100.0, **ci_extra):
    ci = {"budget_s": 300, "job_timeout_s": 203, "total_s": total, "freerouting_exit": "ok",
          "legalize": {"deleted": leg}, "starved": {"deleted": starved}, "reroute": {"remaining_s": remaining}}
    if fr is not None:
        ci["fr_final"] = {"unrouted": fr}
    ci.update(ci_extra)
    return {"board": "b", "status": "ok", "runtime_s": total, "candidate_info": ci,
            "tiers": {"T2_legal_completion": 0.5, "T3_drc_errors": 0,
                      "detail": {"required": 100, "unconnected_legal": lost, "deleted_copper": evald,
                                 "stripped_zone_fills": 0, "prune_rounds": 1, "error_types": {}}}}


def classes(*a, kind="champion", **k):
    return lb.build("x", kind, row(*a, **k))["classes"]


def test_a_and_b_sum_to_lost():
    for lost, fr in ((0, 0), (5, 0), (5, 3), (5, 5), (5, 9), (0, 4)):
        c = classes(lost, fr, leg=2, evald=1)
        assert sum(c.values()) == lost
    assert classes(5, 3, leg=2, evald=1) == {"A_nocap": 3, "B_both": 2}
    assert classes(5, 9) == {"A_nocap": 5}  # fr_unrouted above lost: all of it is A


def test_b_split_by_deletion_counts():
    assert classes(4, 0, leg=1) == {"B_router": 4}
    assert classes(4, 0, starved=1) == {"B_router": 4}
    assert classes(4, 0, evald=1) == {"B_eval": 4}
    assert classes(4, 0, leg=1, evald=1) == {"B_both": 4}
    assert classes(4, 0) == {"B_neither": 4}


def test_time_cap_champion_threshold_is_77():
    assert classes(5, 5, remaining=77.0) == {"A_cap": 5}  # 300 - 20 - 203
    assert classes(5, 5, remaining=77.1) == {"A_nocap": 5}
    skipped = {"reroute": {"skipped": "nothing to reroute"}}
    assert lb.build("x", "champion", row(5, 5, total=100.0, **skipped))["time_cap"] == "no"
    assert lb.build("x", "champion", row(5, 5, total=230.0, **skipped))["time_cap"] == "unknown"
    assert classes(5, 5, total=230.0, **skipped) == {"A_capunk": 5}


def test_plain_uses_freerouting_s_and_has_no_router_deletions():
    def plain(lost, fr, fs, evald=0):
        r = row(lost, fr, evald=evald)
        for k in ("legalize", "starved", "reroute"):
            del r["candidate_info"][k]
        r["candidate_info"]["freerouting_s"] = fs
        return lb.build("p", "plain", r)
    assert plain(5, 5, 203.0)["time_cap"] == "yes"
    assert plain(5, 5, 202.9)["time_cap"] == "no"
    out = plain(6, 2, 50.0, evald=3)
    assert out["router_deleted"] is None
    assert out["classes"] == {"A_nocap": 2, "B_evalpos_rns": 4}
    assert plain(6, 2, 50.0)["classes"] == {"A_nocap": 2, "B_evalzero_rns": 4}


def test_missing_fr_unrouted_is_not_split():
    out = lb.build("x", "champion", row(3, None, leg=4))
    assert out["classes"] == {"U_nosplit": 3}
    assert out["after_router"] is None and out["fr_above_lost"] is False


def test_evaluator_error_row_counts_nothing():
    r = row(None, 1)
    r["tiers"]["detail"]["error"] = "DRCError: legal-completion pruning did not converge"
    out = lb.build("p", "plain", r)
    assert out["evaluator_error"] and out["classes"] == {} and out["lost"] is None
