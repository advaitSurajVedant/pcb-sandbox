"""scoreboard/tools/baseline_rule.py: the unversioned baseline holds the best countable run (pcb-r6i)."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
from eval import compare  # noqa: E402
import baseline_rule  # noqa: E402

META = {"candidate": "c", "evaluator": "e1", "suite": "smoke", "suite_sha256": "x", "budget": {"s": 300},
        "hardware": "h", "kicad_version": "9", "suite_role": "smoke"}


def board(name, t2, clean=False, t1=0, t3=0, t0=True, vias=10):
    return {"board": name, "seed": 0, "status": "ok", "runtime_s": 1.0,
            "tiers": {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2, "T3_drc_errors": t3,
                      "T4_constraint_violations": None, "T5_wl_ratio": 1.0, "T5_vias": vias, "T5_runtime_s": 1.0,
                      "clean_pass": clean, "flags": []}}


def pub(boards, status="e1", meta=None):
    return {"id": "c-smoke-v1", "status": status, "summary_sha256": "s", "meta": dict(meta or META), "boards": boards}


OLD = pub([board(f"b{i}", 0.80) for i in range(6)] + [board("clean", 1.0, clean=True)])


def run(new, old=OLD):
    return baseline_rule.rule(new, old, compare, "e1")


def with_t2(delta):
    n = copy.deepcopy(OLD)
    for b in n["boards"][:6]:
        b["tiers"]["T2_legal_completion"] += delta
    return n


def test_no_incumbent_replaces():
    assert run(OLD, None)["action"] == "replace"


def test_clear_t2_gain_replaces():
    r = run(with_t2(0.05))
    assert r["action"] == "replace" and "mean_T2" in r["reason"]


def test_t2_gain_within_noise_ties_and_keeps():
    r = run(with_t2(0.008))
    assert r["action"] == "keep" and "ties" in r["reason"]


def test_worse_keeps():
    assert run(with_t2(-0.05))["action"] == "keep"


def test_reject_never_replaces_even_with_higher_t2():
    n = with_t2(0.10)
    n["boards"][0]["tiers"]["T1_shorts"] = 3  # a short: PROTOCOL §6 reject
    r = run(n)
    assert r["action"] == "keep" and r["decision"]["decision"] == "reject"


def test_lost_clean_board_is_reject():
    n = with_t2(0.10)
    n["boards"][-1]["tiers"].update(clean_pass=False, T3_drc_errors=1)
    r = run(n)
    assert r["action"] == "keep" and r["decision"]["regressed_boards"] == ["clean"]


def test_t3_breaks_t2_tie():
    old = copy.deepcopy(OLD)
    old["boards"][0]["tiers"]["T3_drc_errors"] = 2
    assert run(with_t2(0.004), old)["action"] == "replace"


def test_not_countable_never_replaces_countable():
    n = with_t2(0.10)
    n["status"] = "informational"
    assert run(n)["action"] == "keep"
    o = copy.deepcopy(OLD)
    o["status"] = "informational"
    assert run(with_t2(-0.05), o)["action"] == "replace"


def test_new_evaluator_supersedes():
    n = with_t2(-0.05)
    n["meta"]["evaluator"] = "e2"
    r = baseline_rule.rule(n | {"status": "e2"}, OLD | {"status": "e2"}, compare, "e2")
    assert r["action"] == "replace" and "not comparable" in r["reason"]


def test_real_history_v7_rejected_v11_ties_v10():
    d = ROOT / "scoreboard/baselines"
    v = {k: json.loads((d / f"fr-keepout-v{k}-smoke-v1.json").read_text()) for k in (6, 7, 10, 11)}
    assert run(v[7], v[6])["decision"]["decision"] == "reject"
    assert run(v[7], v[6])["action"] == "keep"
    assert run(v[11], v[10])["action"] == "keep"
