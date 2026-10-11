"""scoreboard/tools/rows_e5.py: e5 champion rows (mean of 3 A/A runs) and reference rows (pcb-2mc step 4).

The published-file tests read only committed files (scoreboard/), so they run without runs/."""
import hashlib
import json
import statistics
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scoreboard/tools"))
import report_candidate as rc  # noqa: E402
import rows_e5  # noqa: E402

LABELS = ["dev-v2", "dev-v1"]


def load(rel):
    return json.loads((ROOT / rel).read_text())


def tiers(t2, clean=True, t0=True, t1=0, t3=0, flags=()):
    return {"T0_integrity_ok": t0, "T1_shorts": t1, "T2_legal_completion": t2, "T3_drc_errors": t3,
            "clean_pass": clean, "flags": list(flags)}


def run_row(k, t, censored=False, status="ok", capped=(), capped_err=(), runtime=10.0):
    return {"run": k, "id": f"r{k}", "seed": 0, "status": status, "censored": censored, "runtime_s": runtime,
            "cpu_s": 9.0, "input_sha256": "in", "routed_sha256": f"out{k}", "tiers": t,
            "capped_types": list(capped), "capped_error_types": list(capped_err)}


def test_bar_is_the_mean_and_t0_t1_are_the_worst():
    row = rows_e5.champion_board("b", [run_row(1, tiers(1.0)), run_row(2, tiers(0.7, clean=False, t1=2, t3=4)),
                                       run_row(3, tiers(0.9, clean=False, t0=False))])
    assert row["T2"] == round((1.0 + 0.7 + 0.9) / 3, 6) and row["T2_by_run"] == [1.0, 0.7, 0.9]
    assert row["T2_spread"] == round(statistics.stdev([1.0, 0.7, 0.9]), 6)
    assert row["clean_runs"] == 1 and row["clean_by_run"] == [True, False, False]
    assert row["T0_ok"] is False and row["T0_integrity_ok"] is False and row["T1_shorts"] == 2
    assert row["T3_by_run"] == [0, 4, 0] and row["group"] == "real"
    assert row["drc_capped"] is False and row["t3_lower_bound"] is False


def test_censored_run_is_listed_and_not_scored():
    row = rows_e5.champion_board("synth-x", [run_row(1, tiers(1.0)), run_row(2, {}, censored=True, status="timeout"),
                                             run_row(3, tiers(0.5, clean=False))])
    assert row["T2"] == 0.75 and row["T2_by_run"] == [1.0, None, 0.5] and row["censored_runs"] == [2]
    assert row["clean_runs"] == 1 and row["clean_by_run"] == [True, None, False] and row["group"] == "synthetic"
    g = rows_e5.champion_group([row], 3, 300)
    assert g["censored_boards"] == ["synth-x"] and g["run_means_T2"] == [] and g["mean_T2"] == 0.75


def test_error_row_fails_t0_and_counts_zero():
    """The evaluator's board rule: a row flagged error fails T0 even when integrity is ok; its T2 counts 0."""
    err = tiers(None, clean=False, t1=None, t3=None, flags=["error"])
    row = rows_e5.champion_board("b", [run_row(1, tiers(1.0)), run_row(2, err), run_row(3, tiers(1.0))])
    assert row["T0_ok"] is False and row["T0_integrity_ok"] is True and row["error_runs"] == [2]
    assert row["T2"] == round(2 / 3, 6) and row["T1_shorts"] == 0
    ref = [{"board": "b", "status": "ok", "runtime_s": 5.0, "tiers": err, "censored": False, "T0_ok": False,
            "error": "DRCError", "drc_capped": False, "t3_lower_bound": False},
           {"board": "c", "status": "ok", "runtime_s": 300.0, "tiers": tiers(1.0, t1=3, clean=False), "censored": False,
            "T0_ok": True, "error": None, "drc_capped": True, "t3_lower_bound": True}]
    g = rows_e5.reference_group(ref, 300)
    assert g["mean_T2"] == 0.5 and g["T0_failures"] == ["b"] and g["T1_unmeasured"] == ["b"] and g["clean"] == 0
    assert g["T1_shorts_total"] == 3 and g["boards_with_shorts"] == ["c"] and g["errors"] == {"b": "DRCError"}
    assert g["boards_at_or_over_budget"] == ["c"] and g["t3_lower_bound_boards"] == ["c"]


def test_cap_flags_and_worst_helpers():
    capped, err = rows_e5.cap_flags({"capped_types": ["silk_overlap", "solder_mask_bridge"],
                                     "error_types": {"solder_mask_bridge": 199}})
    assert capped == ["silk_overlap", "solder_mask_bridge"] and err == ["solder_mask_bridge"]
    assert rows_e5.cap_flags(None) == ([], [])
    row = rows_e5.champion_board("b", [run_row(1, tiers(1.0), capped=capped, capped_err=err), run_row(2, tiers(1.0))])
    assert row["drc_capped"] and row["t3_lower_bound"] and row["capped_types"] == capped
    assert rows_e5.worst_t0([True, None]) is None and rows_e5.worst_t0([True, True]) is True
    assert rows_e5.worst_t1([None, 3, 1]) == 3 and rows_e5.worst_t1([None]) is None


def test_reference_ahead_rule():
    champ = {"boards": [rows_e5.champion_board(b, [run_row(k, tiers(v)) for k, v in enumerate(vals, 1)])
                        for b, vals in {"a": [0.5, 0.5, 0.5], "b": [0.5, 0.6, 0.7], "c": [0.9, 0.9, 0.9],
                                        "d": [0.5, 0.5, 0.5]}.items()]}
    ref = {"boards": [{"board": "a", "group": "real", "censored": False, "T0_ok": True, "tiers": tiers(0.54)},
                      {"board": "b", "group": "real", "censored": False, "T0_ok": True, "tiers": tiers(0.85)},
                      {"board": "c", "group": "real", "censored": False, "T0_ok": True, "tiers": tiers(0.8)},
                      {"board": "d", "group": "real", "censored": False, "T0_ok": True, "tiers": tiers(0.6, t1=2)}]}
    out = rows_e5.baseline_ahead(champ, ref)
    # largest lead first: d +0.10, a +0.04; b: +0.25 is under 3 x spread 0.1 = 0.3
    assert [x["board"] for x in out["ahead"]] == ["d", "a"]
    assert out["champion_ahead_by_the_same_rule"] == 1  # c
    assert [x["legal_order_ok"] for x in out["ahead"]] == [False, True]  # d has more shorts than the champion


@pytest.mark.parametrize("label", LABELS)
def test_published_champion_means_equal_the_noise_run_means(label):
    """The publish check: group means recomputed from the three runs' rows equal the mean of the noise file's run
    means to 5 decimals (dev-v2 real .93022, dev-v1 real .92333, synthetic .99947)."""
    c, noise = load(rows_e5.champ_file(label)), load(f"scoreboard/noise/e5-{label}.json")
    assert c["status"] == "e5" and c["n_runs"] == 3 and c["champion"] == "fr-keepout@v16"
    assert c["suite_sha256"] == noise["suite_sha256"] and len(c["boards"]) == rows_e5.SUITES[label][1]
    for g, ng in noise["groups"].items():
        rows = [b for b in c["boards"] if b["group"] == g]
        means = [statistics.fmean(float(b["by_run"][k]["tiers"]["T2_legal_completion"] or 0.0) for b in rows)
                 for k in range(3)]
        got, want = statistics.fmean(means), statistics.fmean(ng["run_means_T2"])
        assert round(got, 5) == round(want, 5) == rows_e5.EXPECTED[(label, g)]
        assert [round(m, 6) for m in means] == ng["run_means_T2"] == c["groups"][g]["run_means_T2"]
        assert round(statistics.fmean(b["T2"] for b in rows), 5) == rows_e5.EXPECTED[(label, g)]
        assert c["groups"][g]["clean_by_run"] == ng["run_clean_counts"]


@pytest.mark.parametrize("label", LABELS)
def test_published_champion_rows(label):
    c, noise = load(rows_e5.champ_file(label)), load(f"scoreboard/noise/e5-{label}.json")
    for b in c["boards"]:
        t2 = [float(r["tiers"]["T2_legal_completion"] or 0.0) for r in b["by_run"]]
        nb = noise["boards"][b["board"]]
        assert b["T2"] == round(statistics.fmean(t2), 6) == nb["T2_mean"] and b["T2_spread"] == nb["T2_spread"]
        assert b["clean_runs"] == sum(bool(r["tiers"]["clean_pass"]) for r in b["by_run"])
        assert b["T0_ok"] is all(r["tiers"]["T0_integrity_ok"] is True and "error" not in r["tiers"]["flags"]
                                 for r in b["by_run"])
        assert b["T1_shorts"] == max(r["tiers"]["T1_shorts"] for r in b["by_run"])
        assert b["T3_by_run"] == [r["tiers"]["T3_drc_errors"] for r in b["by_run"]]
        assert isinstance(b["drc_capped"], bool) and isinstance(b["t3_lower_bound"], bool)
        assert b["drc_capped"] == bool(b["capped_types"]) and (b["drc_capped"] or not b["t3_lower_bound"])
        assert all(r["tiers"]["evaluator"] == "e5" for r in b["by_run"])
    capped = [b["board"] for b in c["boards"] if b["drc_capped"]]
    lower = [b["board"] for b in c["boards"] if b["t3_lower_bound"]]
    assert (len(capped), len(lower)) == {"dev-v2": (13, 2), "dev-v1": (1, 0)}[label]
    assert sorted(lower) == noise["drc_cap"]["boards_with_a_capped_error_type"]
    assert c["drc_cap"]["t1_t2_types_capped"] == []


@pytest.mark.parametrize("label", LABELS)
def test_published_reference_is_one_rebuildable_run(label):
    r = load(rows_e5.ref_file(label))
    assert r["status"] == "e5" and r["n_runs"] == 1 and "ONE run" in r["runs_note"]
    assert r["meta"]["evaluator"] == "e5" and r["meta"]["eval_commit"].startswith(rows_e5.RELEASE_COMMIT)
    assert hashlib.sha256(rc.rebuild_summary_text(r).encode()).hexdigest() == r["summary_sha256"]
    assert len(r["boards"]) == rows_e5.SUITES[label][1]
    for b in r["boards"]:
        assert isinstance(b["drc_capped"], bool) and isinstance(b["t3_lower_bound"], bool)
        assert b["drc_capped"] == bool(b["detail"].get("capped_types"))
    scored = [float(b["tiers"]["T2_legal_completion"] or 0.0) for b in r["boards"]]
    assert abs(statistics.fmean(scored) - r["aggregate"]["mean_T2"]) < 1e-9
    assert sum(not b["T0_ok"] for b in r["boards"]) == r["aggregate"]["T0_failures"]
    assert sum(len(g["T0_failures"]) for g in r["groups"].values()) == r["aggregate"]["T0_failures"]
    assert sum(g["clean"] for g in r["groups"].values()) == round(r["aggregate"]["clean_pass_rate"] * len(r["boards"]))


def e5_block():
    """The e5 block of scoreboard/champions.json: the live block until the e6 block was published (pcb-npg step 3,
    scoreboard/tools/rows_e6.py), under "previous" since then. Its content must not change with the move."""
    ch = load("scoreboard/champions.json")
    while ch and ch.get("evaluator") != "e5":
        ch = ch.get("previous")
    assert ch, "scoreboard/champions.json holds no e5 block"
    return ch


def test_champions_json_points_at_the_e5_rows():
    ch = e5_block()
    assert ch["evaluator"] == "e5" and ch["release_commit"].startswith(rows_e5.RELEASE_COMMIT)
    assert ch["previous"]["evaluator"] == "e3" and ch["previous"]["previous"]["evaluator"] == "e2"
    assert ch["previous"]["suites"]["dev-v1"]["champion_evaluator"] == "e3"
    assert load("scoreboard/champions.json")["suites"]["smoke-v1"]["champion_evaluator"] == "e3"
    assert "smoke-v1 has no e5 rows" in ch["note"]
    for label in LABELS:
        cs = ch["suites"][label]
        assert cs["champion"] == "fr-keepout@v16" and cs["champion_evaluator"] == "e5" and "champion_run" not in cs
        assert cs["champion_results"] == rows_e5.champ_file(label) and cs["reference_results"] == rows_e5.ref_file(label)
        text = (ROOT / cs["champion_results"]).read_bytes()
        assert hashlib.sha256(text).hexdigest() == cs["champion_results_sha256"]
        c, r = json.loads(text), load(cs["reference_results"])
        assert cs["suite_sha256"] == c["suite_sha256"] == r["meta"]["suite_sha256"]
        assert cs["champion_runs_sha256"] == [x["summary_sha256"] for x in c["runs"]] and len(cs["champion_runs"]) == 3
        assert cs["champion_mean_T2"] == {g: x["mean_T2"] for g, x in c["groups"].items()}
        assert cs["reference_run"] == r["run"]["summary"] and cs["reference_evaluator"] == "e5"
        assert cs["reference_baseline"] == "freerouting-2.4.1" and cs["reference_runs"] == 1


def test_stored_runs_still_match_when_present():
    """With runs/ on disk (not in git), the generator's own checks must still pass; it writes nothing."""
    if not all((ROOT / "runs/eval" / rid / "dev-v2/summary.json").exists()
               for rid in [*rows_e5.CH_RUNS, rows_e5.REF_RUN]) or not (rows_e5.HERE / "job1-record.json").exists():
        pytest.skip("runs/eval A/A runs are not on this machine")
    for label in LABELS:
        cs = e5_block()["suites"][label]
        for p, s in zip([*cs["champion_runs"], cs["reference_run"]],
                        [*cs["champion_runs_sha256"], load(cs["reference_results"])["summary_sha256"]]):
            assert hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == s
