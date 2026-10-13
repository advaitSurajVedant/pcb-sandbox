"""eval/compare.py: per-board lexicographic order, seed averaging, paired bootstrap and the promotion gate."""
import pytest

from eval import compare


def row(board, T0=True, T1=0, T2=1.0, T3=0, wl=1.2, vias=10, rt=5.0, seed=0, flags=None, clean=None):
    fl = list(flags or [])
    if clean is None:
        clean = T0 is True and T1 == 0 and T2 == 1.0 and T3 == 0 and "error" not in fl
    return {"board": board, "seed": seed, "tiers": {
        "T0_integrity_ok": T0, "T1_shorts": T1, "T2_legal_completion": T2, "T3_drc_errors": T3,
        "T4_constraint_violations": None, "T5_wl_ratio": wl, "T5_vias": vias, "T5_runtime_s": rt,
        "clean_pass": clean, "flags": fl}}


def err(board, seed=0):
    return row(board, T0=False, T1=None, T2=None, T3=None, wl=None, vias=None, rt=None, seed=seed,
               flags=["error"], clean=False)


def bv(**kw):
    return compare.board_value([row("b", **kw)["tiers"]])


META = {"evaluator": "e1", "suite": "dev", "suite_sha256": "x", "budget": {"wall_s_per_board": 300},
        "hardware": "h", "kicad_version": "9.0.8"}


@pytest.mark.parametrize("a,b,res,tier", [
    (dict(), dict(T0=False), "win", "T0"),
    (dict(T1=1), dict(T1=0, T2=0.0), "loss", "T1"),          # a short loses to an empty board
    (dict(T2=0.996), dict(T2=1.0), "tie", None),             # within the 0.005 tolerance ...
    (dict(T2=0.990), dict(T2=1.0), "loss", "T2"),            # ... beyond it
    (dict(T2=0.9, T3=0), dict(T2=1.0, T3=50), "loss", "T2"),  # lexicographic: T2 before T3
    (dict(T3=1), dict(T3=2), "win", "T3"),
    (dict(wl=1.20), dict(wl=1.21), "tie", None),              # < 2 % wire length difference
    (dict(wl=1.20), dict(wl=1.30), "win", "T5_wl_ratio"),
    (dict(wl=1.3, vias=1), dict(wl=1.2, vias=50), "loss", "T5_wl_ratio"),  # wl before vias
    (dict(vias=10), dict(vias=12), "win", "T5_vias"),
    (dict(vias=0), dict(vias=0), "tie", None),
    (dict(rt=5.0), dict(rt=5.4), "tie", None),               # runtime needs > 10 %
    (dict(rt=5.0), dict(rt=6.0), "win", "T5_runtime_s"),
])
def test_compare_board(a, b, res, tier):
    assert compare.compare_board(bv(**a), bv(**b)) == (res, tier)


def test_error_ranks_below_every_real_result():
    e = compare.board_value([err("b")["tiers"]])
    worst_real = bv(T0=False, T1=500, T2=0.0, T3=999)
    assert compare.compare_board(e, worst_real) == ("loss", "T1")
    assert compare.compare_board(worst_real, e) == ("win", "T1")
    assert compare.compare_board(e, e) == ("tie", None)


def test_seed_average_and_fail_closed():
    rs = [row("b", T2=1.0, seed=0)["tiers"], row("b", T2=0.5, T3=2, seed=1, clean=False)["tiers"]]
    v = compare.board_value(rs)
    assert v["T0"] and v["T2"] == 0.75 and v["T3"] == 1.0 and v["clean"] == 0.5
    v = compare.board_value(rs + [err("b", 2)["tiers"]])
    assert not v["T0"] and v["T2"] is None and v["T1"] is None   # one error seed spoils the board


def test_copy_flag_counts_as_integrity_failure():
    v = compare.board_value([row("b", flags=["copy"])["tiers"]])
    assert v["T0"] is False and v["clean"] == 0.0


def test_bootstrap_deterministic_and_sane():
    d = [0.1, 0.0, 0.2, 0.1, -0.05] * 4
    a, b = compare.bootstrap(d), compare.bootstrap(d)
    assert a == b and a["lo"] <= a["mean"] <= a["hi"] and a["n"] == 20
    z = compare.bootstrap([0.0] * 10)
    assert z["lo"] == z["hi"] == 0.0
    assert compare.bootstrap([])["mean"] is None


def boards(n, **kw):
    return [row(f"b{i:02d}", **kw) for i in range(n)]


def test_promote_on_dev_when_completion_improves():
    A = boards(20)
    B = boards(10) + [row(f"b{i:02d}", T2=0.8, clean=False) for i in range(10, 20)]
    d = compare.decide(A, B, META, META, "dev")
    assert d["decision"] == "promote" and d["wins"] == 10 and d["conditions"]["3_improves"]


def test_smoke_never_promotes():
    A = boards(20)
    B = boards(10) + [row(f"b{i:02d}", T2=0.8, clean=False) for i in range(10, 20)]
    d = compare.decide(A, B, META, META, "smoke")
    assert d["decision"] == "inconclusive" and "dev" in d["reason"]


def test_dev_v1_only_guards_under_e5():
    """e5: run_suite gives dev-v1 (suite "dev") role "guard", which may reject but never promote."""
    from eval import run_suite

    assert run_suite.SUITE_ROLES.get("dev") == "guard" and "dev-v2" not in run_suite.SUITE_ROLES
    A = boards(20)
    B = boards(10) + [row(f"b{i:02d}", T2=0.8, clean=False) for i in range(10, 20)]
    assert compare.decide(A, B, META, META, "guard")["decision"] == "inconclusive"
    assert compare.decide(B, A, META, META, "guard")["decision"] == "reject"


def test_reject_on_a_single_short():
    A = boards(19) + [row("b19", T1=1, clean=False)]
    B = boards(10, T2=0.5, clean=False) + [row(f"b{i:02d}", T2=0.5, clean=False) for i in range(10, 20)]
    d = compare.decide(A, B, META, META, "dev")
    assert d["decision"] == "reject" and not d["conditions"]["1_integrity_and_no_shorts"]


def test_reject_on_regression_of_a_solved_board():
    A = boards(19) + [row("b19", T2=0.99, clean=False)]
    B = boards(20)
    d = compare.decide(A, B, META, META, "dev")
    assert d["decision"] == "reject" and d["regressed_boards"] == ["b19"]


def test_regression_suite_board_missing_blocks_promotion():
    A = boards(20)
    B = boards(10) + [row(f"b{i:02d}", T2=0.8, clean=False) for i in range(10, 20)]
    d = compare.decide(A, B, META, META, "dev", regression={"old-board": 1.0})
    assert d["decision"] == "reject" and d["regressed_boards"] == ["old-board"]


def test_equal_t0_t3_then_t5_majority_promotes():
    A = boards(20, wl=1.0)
    B = boards(20, wl=1.2)
    d = compare.decide(A, B, META, META, "dev")
    assert d["decision"] == "promote" and d["per_tier"] == {"T5_wl_ratio": {"win": 20, "loss": 0}}


def test_t5_majority_does_not_count_if_t0_t3_differ():
    # A loses one board on T3, so neither the T5 majority nor dominance (ADR-0006) gives condition 3.
    A = [row("b00", T3=2, clean=False)] + boards(20, wl=1.0)[1:]
    B = [row("b00", T3=1, clean=False)] + [row(f"b{i:02d}", wl=1.2) for i in range(1, 20)]
    d = compare.decide(A, B, META, META, "dev")
    assert not d["dominates_t0_t3"]
    assert not d["conditions"]["3_improves"] and d["decision"] == "inconclusive"


def test_one_t3_win_with_t5_majority_now_promotes_by_dominance():
    # The pre-ADR-0006 fixture of the test above: one T3 win, no T0..T3 loss -> condition 3 via dominance.
    A = [row("b00", T3=1, clean=False)] + boards(20, wl=1.0)[1:]
    B = [row("b00", T3=2, clean=False)] + [row(f"b{i:02d}", wl=1.2) for i in range(1, 20)]
    d = compare.decide(A, B, META, META, "dev")
    assert d["dominates_t0_t3"] and d["conditions"]["3_improves"] and d["decision"] == "promote"


def dev_v1_like(t2_loss=False, n=97, runtime_losses=58):
    """3 T2 wins on n boards (B below 1.0 there), optional 1 T2 loss on a board B does not pass clean,
    A slower by > 10% on `runtime_losses` boards (T5 losses), the rest tied: the v15-vs-v13 dev-v1 shape."""
    A, B = [], []
    for i in range(n):
        k = f"b{i:02d}"
        rt_a = 5.6 if 3 <= i < 3 + runtime_losses else 5.0
        if i in (0, 1, 2):
            A.append(row(k, rt=rt_a))
            B.append(row(k, T2=(0.1, 0.875, 0.9)[i], clean=False))
        elif t2_loss and i == 3:
            A.append(row(k, T2=0.8, clean=False, rt=rt_a))
            B.append(row(k, T2=0.9, clean=False))
        else:
            A.append(row(k, rt=rt_a))
            B.append(row(k))
    return A, B


def test_three_t2_wins_no_t0_t3_loss_on_97_boards_promotes_on_dev():
    A, B = dev_v1_like()
    d = compare.decide(A, B, META, META, "dev")
    assert d["bootstrap"]["T2"]["lo"] == 0.0 and d["bootstrap"]["clean_pass"]["lo"] == 0.0  # not "better"
    assert d["per_tier"]["T2"] == {"win": 3, "loss": 0} and d["per_tier"]["T5_runtime_s"]["loss"] == 58
    assert d["dominates_t0_t3"] and d["conditions"]["3_improves"]
    assert d["decision"] == "promote" and d["losses"] == 58


def test_three_t2_wins_plus_one_t2_loss_does_not_pass_by_dominance():
    A, B = dev_v1_like(t2_loss=True)
    d = compare.decide(A, B, META, META, "dev")
    assert d["per_tier"]["T2"] == {"win": 3, "loss": 1}
    assert not d["dominates_t0_t3"] and not d["conditions"]["3_improves"] and d["decision"] == "inconclusive"


def test_all_t0_t3_ties_still_use_the_t4_t5_majority():
    A, B = boards(20, wl=1.0), boards(20, wl=1.2)
    d = compare.decide(A, B, META, META, "dev")
    assert not d["dominates_t0_t3"] and d["conditions"]["3_improves"] and d["decision"] == "promote"
    A = boards(8, wl=1.0) + [row(f"b{i:02d}", wl=1.4) for i in range(8, 20)]
    d = compare.decide(A, B, META, META, "dev")
    assert d["wins"] == 8 and d["losses"] == 12
    assert not d["dominates_t0_t3"] and not d["conditions"]["3_improves"] and d["decision"] == "inconclusive"


def test_dominance_on_smoke_never_promotes():
    A, B = dev_v1_like(n=14, runtime_losses=5)
    d = compare.decide(A, B, META, META, "smoke")
    assert d["dominates_t0_t3"] and all(d["conditions"].values())
    assert d["decision"] == "inconclusive" and "dev" in d["reason"]


def test_identical_runs_are_inconclusive():
    d = compare.decide(boards(20), boards(20), META, META, "dev")
    assert d["decision"] == "inconclusive" and d["ties"] == 20


def test_mismatched_conditions_are_not_comparable():
    d = compare.decide(boards(20), boards(20, T2=0.5, clean=False), META, META | {"budget": {"wall_s_per_board": 600}},
                       "dev")
    assert d["decision"] == "inconclusive" and d["mismatch"] == ["budget"]


def test_board_sets_must_match():
    with pytest.raises(ValueError):
        compare.decide(boards(3), boards(4), META, META, "dev")


def test_significantly_worse_completion_rejects_on_smoke():
    A = boards(20, T2=0.5, clean=False)
    d = compare.decide(A, boards(20), META, META, "smoke")
    assert d["decision"] == "reject"


def test_aggregate():
    rows = boards(3) + [err("b03")]
    a = compare.aggregate(rows)
    assert a["n"] == 4 and a["clean_pass_rate"] == 0.75 and a["T0_failures"] == 1 and a["T1_unmeasured"] == 1
    assert a["mean_T2"] == 0.75 and a["mean_T3"] == 0.0 and a["T3_unmeasured"] == 1


# --- comparison release g1: condition 2's clean half leaves out the boards that flip between B's rows ---

def bar3(flip_clean=(True, True, False)):
    """A bar of 3 runs on 56 boards (one row a run): 20 clean in every run, 35 unclean in every run (one DRC
    error each) and the board `flip`, clean in some runs only."""
    rows = [row(f"c{i}") for i in range(20) for _ in range(3)]
    rows += [row(f"u{i}", T3=1) for i in range(35) for _ in range(3)]
    return rows + [row("flip", T3=0 if c else 1) for c in flip_clean]


def one_run(flip_clean=False, **over):
    """One run on the same 56 boards, equal to the bar on its steady boards except where `over` names a board."""
    rows = [row(f"c{i}") for i in range(20)] + [row(f"u{i}", T3=1) for i in range(35)]
    rows.append(row("flip", T3=0 if flip_clean else 1))
    return [row(r["board"], **over[r["board"]]) if r["board"] in over else r for r in rows]


def test_g1_a_flipping_board_is_left_out_of_the_clean_half_only():
    d = compare.decide(one_run(), bar3(), META, META, "dev")
    b = d["bootstrap"]
    assert d["clean_left_out"] == ["flip"] and d["params"]["GATE"] == "g1"
    assert b["clean_pass"]["n"] == 56 and b["clean_pass"]["lo"] < -compare.GATE_EPS  # the test before g1 fails here
    assert b["clean_pass_steady"] == {"n": 55, "mean": 0.0, "lo": 0.0, "hi": 0.0}
    assert d["conditions"]["2_not_worse"] and d["conditions"]["4_no_regression"]
    # the completion half still counts the left-out board: the same run with `flip` unrouted fails condition 2
    d = compare.decide(one_run(flip={"T2": 0.0}), bar3(), META, META, "dev")
    assert d["clean_left_out"] == ["flip"] and d["bootstrap"]["clean_pass_steady"]["lo"] == 0.0
    assert d["bootstrap"]["T2"]["n"] == 56 and d["bootstrap"]["T2"]["lo"] < -compare.GATE_EPS
    assert not d["conditions"]["2_not_worse"]


def test_g1_a_board_clean_in_every_bar_run_and_unclean_for_the_candidate_still_rejects():
    d = compare.decide(one_run(flip_clean=True, c0={"T3": 1}), bar3(), META, META, "dev")
    assert d["clean_left_out"] == ["flip"] and d["regressed_boards"] == ["c0"]
    assert d["bootstrap"]["clean_pass_steady"]["n"] == 55
    assert d["bootstrap"]["clean_pass_steady"]["lo"] < -compare.GATE_EPS
    assert not d["conditions"]["2_not_worse"] and not d["conditions"]["4_no_regression"]
    assert d["decision"] == "reject"


@pytest.mark.parametrize("over,holds", [({}, True), ({"c0": {"T3": 1}}, False), ({"u0": {}}, True),
                                        ({"c0": {"T2": 0.5}, "u1": {}}, False)])
def test_g1_with_one_row_a_board_in_the_bar_nothing_is_left_out(over, holds):
    d = compare.decide(one_run(**over), one_run(), META, META, "dev")
    b = d["bootstrap"]
    assert d["clean_left_out"] == [] and b["clean_pass_steady"] == b["clean_pass"]
    before_g1 = b["T2"]["lo"] >= -compare.GATE_EPS and b["clean_pass"]["lo"] >= -compare.GATE_EPS
    assert d["conditions"]["2_not_worse"] == before_g1 == holds


def test_g1_no_steady_board_fails_the_clean_half():
    B = [row("a", T3=t) for t in (0, 1)] + [row("b", T3=t) for t in (1, 0)]
    d = compare.decide([row("a"), row("b")], B, META, META, "dev")
    assert d["clean_left_out"] == ["a", "b"] and d["bootstrap"]["clean_pass_steady"]["lo"] is None
    assert not d["conditions"]["2_not_worse"] and d["decision"] == "inconclusive"
