"""scoreboard/tools/rows_e6.py: e6 bar of fr-keepout@v21 (mean of 3 A/A runs) and the e6 re-scored reference rows
(pcb-npg step 3).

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
import rows_e5  # noqa: E402
import rows_e6  # noqa: E402

LABELS = ["dev-v2", "dev-v1"]
HORTI = "pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4"
SAME_TIERS = ("T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors", "T4_constraint_violations",
              "T5_vias", "clean_pass", "flags")


def load(rel):
    return json.loads((ROOT / rel).read_text())


def test_core_is_a_private_copy_of_rows_e5():
    core = rows_e6.load_core()
    assert core is not rows_e5 and core.RELEASE == "e6" and core.CH_RUNS == rows_e6.CH_RUNS
    assert core.champ_file("dev-v2") == "scoreboard/baselines/fr-keepout-v21-e6-dev-v2.json"
    assert rows_e5.RELEASE == "e5" and rows_e5.CHAMPION == "fr-keepout@v16"
    assert rows_e5.champ_file("dev-v2") == "scoreboard/baselines/fr-keepout-v16-e5-dev-v2.json"


@pytest.mark.parametrize("label", LABELS)
def test_published_bar_means_equal_the_noise_run_means(label):
    """The publish check of pcb-npg step 3: the champion's group means recomputed from the three runs' rows equal
    the noise file's means to 5 decimals (dev-v2 real .95096, dev-v1 real .98287, synthetic 1.0)."""
    c, noise = load(rows_e6.champ_file(label)), load(f"scoreboard/noise/e6-{label}.json")
    assert c["status"] == "e6" and c["n_runs"] == 3 and c["champion"] == "fr-keepout@v21"
    assert c["router_commit"] == "f5d8428" and c["release_commit"].startswith("cce1b7c")
    assert c["suite_sha256"] == noise["suite_sha256"] and len(c["boards"]) == rows_e6.SUITES[label][1]
    for g, ng in noise["groups"].items():
        rows = [b for b in c["boards"] if b["group"] == g]
        means = [statistics.fmean(float(b["by_run"][k]["tiers"]["T2_legal_completion"] or 0.0) for b in rows)
                 for k in range(3)]
        got, want = statistics.fmean(means), statistics.fmean(ng["run_means_T2"])
        assert round(got, 5) == round(want, 5) == rows_e6.EXPECTED[(label, g)]
        assert [round(m, 6) for m in means] == ng["run_means_T2"] == c["groups"][g]["run_means_T2"]
        assert round(statistics.fmean(b["T2"] for b in rows), 5) == rows_e6.EXPECTED[(label, g)]
        assert c["groups"][g]["clean_by_run"] == ng["run_clean_counts"]
        assert c["groups"][g]["T0_failures"] == 0 and c["groups"][g]["error_boards"] == []
        assert c["groups"][g]["censored_boards"] == []


@pytest.mark.parametrize("label", LABELS)
def test_published_bar_rows(label):
    c, noise = load(rows_e6.champ_file(label)), load(f"scoreboard/noise/e6-{label}.json")
    for b in c["boards"]:
        t2 = [float(r["tiers"]["T2_legal_completion"] or 0.0) for r in b["by_run"]]
        nb = noise["boards"][b["board"]]
        assert b["T2"] == round(statistics.fmean(t2), 6) == nb["T2_mean"] and b["T2_spread"] == nb["T2_spread"]
        assert b["T2_by_run"] == nb["T2_by_run"] and b["clean_by_run"] == nb["clean_by_run"]
        assert b["clean_runs"] == sum(bool(r["tiers"]["clean_pass"]) for r in b["by_run"])
        assert b["T0_ok"] is True and b["T1_shorts"] == max(r["tiers"]["T1_shorts"] for r in b["by_run"])
        assert b["T3_by_run"] == [r["tiers"]["T3_drc_errors"] for r in b["by_run"]]
        assert b["drc_capped"] == bool(b["capped_types"]) and (b["drc_capped"] or not b["t3_lower_bound"])
        assert all(r["tiers"]["evaluator"] == "e6" for r in b["by_run"])
    lower = [b["board"] for b in c["boards"] if b["t3_lower_bound"]]
    assert sorted(lower) == sorted(noise["drc_cap"]["boards_with_a_capped_error_type"])
    assert c["drc_cap"]["t1_t2_types_capped"] == []


def test_bar_names_the_known_scorer_defect_and_the_load_window():
    """prog-cc's three rows carry the pad-offset defect of the released scorer (pcb-t83: T2 .984848, T3 2 in each
    run); the bar keeps them and says so."""
    c = load(rows_e6.champ_file("dev-v2"))
    assert len(c["notes"]) == 2 and "prog-cc" in c["notes"][0] and "pcb-t83" in c["notes"][0]
    assert "aa2 stays" in c["notes"][1] and load(rows_e6.champ_file("dev-v1"))["notes"] == []
    b = next(b for b in c["boards"] if "prog-cc" in b["board"])
    assert b["T2_by_run"] == [0.984848] * 3 and b["T3_by_run"] == [2, 2, 2] and b["clean_runs"] == 0
    assert e6_block()["suites"]["dev-v2"]["bar_notes"] == c["notes"]


def e6_block():
    """The e6 block of scoreboard/champions.json: the live block until the e7 block was published (pcb-cead,
    scoreboard/tools/rows_e7.py), under "previous" since then. Its content must not change with the move."""
    ch = load("scoreboard/champions.json")
    while ch and ch.get("evaluator") != "e6":
        ch = ch.get("previous")
    assert ch, "scoreboard/champions.json holds no e6 block"
    return ch


@pytest.mark.parametrize("label", LABELS)
def test_published_reference_is_a_rescore_of_the_e5_run(label):
    r, e5 = load(rows_e6.ref_file(label)), load(rows_e5.ref_file(label))
    assert r["status"].startswith("e6 re-score") and r["n_runs"] == 1 and "no run under e6" in r["runs_note"]
    assert "summary_sha256" not in r and "meta" not in r
    rs = r["rescore"]
    assert rs["evaluator"] == "e6" and rs["prune_cap"] == 200 and rs["routed_under"]["evaluator"] == "e5"
    assert rs["from_run_summary_sha256"] == e5["summary_sha256"] and rs["from_results"] == rows_e5.ref_file(label)
    assert rs["rows"] == len(r["boards"]) == rows_e6.SUITES[label][1]
    old, changed = {b["board"]: b for b in e5["boards"]}, []
    for b in r["boards"]:
        o = old[b["board"]]
        assert b["input_sha256"] == o["input_sha256"] and b["routed_sha256"] == o["routed_sha256"]
        assert b["tiers"]["evaluator"] == "e6" and o["tiers"]["evaluator"] == "e5"
        same = all(b["tiers"][k] == o["tiers"][k] for k in SAME_TIERS)
        assert same == b["e5_row"]["equal"]
        if not same:
            changed.append(b["board"])
            assert o["error"], "only a row that was an error row under e5 may change"
        assert isinstance(b["drc_capped"], bool) and b["drc_capped"] == bool(b["detail"].get("capped_types"))
    assert changed == rs["rows_changed"] == {"dev-v2": [HORTI], "dev-v1": []}[label]
    assert rs["rows_equal_to_the_e5_row"] == len(r["boards"]) - len(changed)
    scored = [float(b["tiers"]["T2_legal_completion"] or 0.0) for b in r["boards"]]
    assert abs(statistics.fmean(scored) - r["aggregate"]["mean_T2"]) < 1e-9
    assert sum(not b["T0_ok"] for b in r["boards"]) == r["aggregate"]["T0_failures"]
    assert sum(len(g["T0_failures"]) for g in r["groups"].values()) == r["aggregate"]["T0_failures"]
    assert sum(g["clean"] for g in r["groups"].values()) == round(r["aggregate"]["clean_pass_rate"] * len(r["boards"]))


def test_the_e5_error_row_is_scored_under_e6():
    """e6 raised the prune cap from 30 to 200: the e5 error row needs 32 rounds (the replay's prediction, pcb-1w2)."""
    b = next(b for b in load(rows_e6.ref_file("dev-v2"))["boards"] if b["board"] == HORTI)
    assert b["e5_row"]["error"].endswith("pruning did not converge") and b["error"] is None and b["T0_ok"] is True
    assert b["detail"]["prune_rounds"] == 32 and round(b["tiers"]["T2_legal_completion"], 4) == 0.9281
    assert b["tiers"]["T1_shorts"] == 0 and b["tiers"]["T3_drc_errors"] == 145


def test_champions_json_points_at_the_e6_rows():
    ch = e6_block()
    assert ch["evaluator"] == "e6" and ch["release_commit"].startswith(rows_e6.RELEASE_COMMIT)
    assert ch["previous"]["evaluator"] == "e5" and ch["previous"]["previous"]["evaluator"] == "e3"
    assert load("scoreboard/champions.json")["suites"]["smoke-v1"]["champion_evaluator"] == "e3"
    assert "smoke-v1 is not touched" in ch["note"]
    assert "promote-fr-keepout-v21" in ch["decided_by"] and "pcb-npg" in ch["decided_by"]
    v21 = load(rows_e6.V21_E5_REPORT)
    assert v21["hidden_test"] == rows_e6.HIDDEN_TEST and v21["line_gain"]["verdict"] == "yes"
    for label in LABELS:
        cs, old = ch["suites"][label], ch["previous"]["suites"][label]
        assert cs["champion"] == "fr-keepout@v21" and cs["champion_router_commit"] == "f5d8428"
        assert cs["champion_evaluator"] == "e6" and "champion_run" not in cs and "reference_run" not in cs
        assert old["champion"] == "fr-keepout@v16" == cs["previous_champion"]["champion"]
        assert old["champion_evaluator"] == "e5" and cs["previous_champion"]["champion_results"] == old["champion_results"]
        assert cs["champion_results"] == rows_e6.champ_file(label) and cs["reference_results"] == rows_e6.ref_file(label)
        text = (ROOT / cs["champion_results"]).read_bytes()
        assert hashlib.sha256(text).hexdigest() == cs["champion_results_sha256"]
        assert hashlib.sha256((ROOT / cs["reference_results"]).read_bytes()).hexdigest() == cs["reference_results_sha256"]
        c, r = json.loads(text), load(cs["reference_results"])
        assert cs["suite_sha256"] == c["suite_sha256"] == r["suite_sha256"]
        assert cs["champion_runs_sha256"] == [x["summary_sha256"] for x in c["runs"]] and len(cs["champion_runs"]) == 3
        assert cs["champion_mean_T2"] == {g: x["mean_T2"] for g, x in c["groups"].items()}
        noise = load(cs["noise"])
        assert cs["noise"] == f"scoreboard/noise/e6-{label}.json"
        assert cs["noise_floor"] == {g: x["noise_floor"] for g, x in noise["groups"].items()}
        assert cs["reference_evaluator"] == "e6" and cs["reference_rescored_from"] == r["rescore"]["from_run"]
    assert round(ch["suites"]["dev-v2"]["noise_floor"]["real"], 6) == 0.005145


def test_stored_runs_still_match_when_present():
    """With runs/ on disk (not in git), the three run summaries still have the sha256 the champion file names."""
    if not all((ROOT / "runs/eval" / rid / "dev-v2/summary.json").exists() for rid in rows_e6.CH_RUNS):
        pytest.skip("runs/eval A/A runs are not on this machine")
    for label in LABELS:
        cs = e6_block()["suites"][label]
        for p, s in zip(cs["champion_runs"], cs["champion_runs_sha256"]):
            assert hashlib.sha256((ROOT / p).read_bytes()).hexdigest() == s
