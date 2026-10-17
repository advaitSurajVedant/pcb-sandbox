"""scoreboard/tools/rows_e7.py: e7 bar of fr-keepout@v21 (mean of 3 composed runs), the e7 re-scored reference rows
and the e7 block of champions.json (pcb-cead). The published-file tests read only committed files."""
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
import rows_e7  # noqa: E402

LABELS = ["dev-v2", "dev-v1"]
PROG, BADGE = "pcbench__prog-cc-100mA_prog-cc-100mA", "pcbench__badge2016_Badge_init"


def load(rel):
    return json.loads((ROOT / rel).read_text())


def test_core_is_a_private_copy_of_rows_e5():
    core = rows_e7.load_core()
    assert core is not rows_e5 and core.RELEASE == "e7" and core.CH_RUNS == rows_e7.CH_RUNS
    assert core.champ_file("dev-v2") == "scoreboard/baselines/fr-keepout-v21-e7-dev-v2.json"
    assert rows_e5.RELEASE == "e5" and rows_e5.champ_file("dev-v2") == "scoreboard/baselines/fr-keepout-v16-e5-dev-v2.json"


def test_diff_keys_reads_the_tier_vector_without_the_runtime():
    a = {"T0_integrity_ok": True, "T1_shorts": 0, "T2_legal_completion": 0.9, "T3_drc_errors": 2, "clean_pass": False,
         "flags": [], "T5_runtime_s": 3.0}
    assert rows_e7.diff_keys(a, dict(a) | {"T5_runtime_s": 9.0}) == []
    assert rows_e7.diff_keys(a, dict(a) | {"T2_legal_completion": 1.0, "clean_pass": True}) == [
        "T2_legal_completion", "clean_pass"]
    assert rows_e7.diff_keys(a, None) == ["T0_integrity_ok", "T1_shorts", "T2_legal_completion", "T3_drc_errors",
                                         "clean_pass", "flags"]


GOOD_T = {"exit": 0, "evaluator": "e7", "cap": 200, "run": rows_e7.REF_RUN,
          "sha_ok": {"input_is_row": True, "routed_is_row": True, "stored_unchanged_after": True}}
GOOD_C = {"input_sha256": "i", "routed_sha256": "r", "tiers": {"evaluator": "e7"}}
GOOD_B = {"input_sha256": "i", "routed_sha256": "r"}


def test_reference_row_with_its_witness_is_taken():
    assert rows_e7.ref_row_ok(GOOD_T, GOOD_C, GOOD_B) is True


@pytest.mark.parametrize("t,c,b", [
    ({"exit": 1}, {}, {}), ({"evaluator": "e6"}, {}, {}), ({"cap": 30}, {}, {}), ({"not_scored": "x"}, {}, {}),
    ({"run": "fr-keepout@v21-e6-aa1"}, {}, {}), ({"sha_ok": {"input_is_row": True, "routed_is_row": True}}, {}, {}),
    ({"sha_ok": {"input_is_row": True, "routed_is_row": True, "stored_unchanged_after": False}}, {}, {}),
    ({}, {"input_sha256": "other"}, {}), ({}, {"routed_sha256": "other"}, {}), ({}, {"tiers": {"evaluator": "e6"}}, {}),
    ({}, {"tiers": None}, {}), ({}, {"routed_sha256": None}, {"routed_sha256": None}),
])
def test_reference_row_without_its_witness_is_not_taken(t, c, b):
    assert rows_e7.ref_row_ok(GOOD_T | t, GOOD_C | c, GOOD_B | b) is False


@pytest.mark.parametrize("label", LABELS)
def test_published_bar_means_equal_the_noise_run_means(label):
    """The publish check: the group means recomputed from the three composed runs' rows equal the noise file's
    means to 5 decimals (dev-v2 real .95123, dev-v1 real .98287, synthetic 1.0)."""
    c, noise = load(rows_e7.champ_file(label)), load(f"scoreboard/noise/e7-{label}.json")
    assert c["status"] == "e7" and c["n_runs"] == 3 and c["champion"] == "fr-keepout@v21"
    assert c["router_commit"] == "f5d8428" and c["release_commit"].startswith("fdd5eef")
    assert c["suite_sha256"] == noise["suite_sha256"] and len(c["boards"]) == rows_e7.SUITES[label][1]
    assert all(c["composed"]) and [x["n"] for x in c["composed"]] == [1, 2, 3]
    for g, ng in noise["groups"].items():
        rows = [b for b in c["boards"] if b["group"] == g]
        means = [statistics.fmean(float(b["by_run"][k]["tiers"]["T2_legal_completion"] or 0.0) for b in rows)
                 for k in range(3)]
        assert round(statistics.fmean(means), 5) == round(statistics.fmean(ng["run_means_T2"]), 5) \
            == rows_e7.EXPECTED[(label, g)]
        assert [round(m, 6) for m in means] == ng["run_means_T2"] == c["groups"][g]["run_means_T2"]
        assert c["groups"][g]["clean_by_run"] == ng["run_clean_counts"]
        assert c["groups"][g]["T0_failures"] == 0 and c["groups"][g]["error_boards"] == []
        assert c["groups"][g]["censored_boards"] == []
    for b in c["boards"]:
        nb = noise["boards"][b["board"]]
        assert b["T2"] == nb["T2_mean"] and b["T2_spread"] == nb["T2_spread"] and b["T2_by_run"] == nb["T2_by_run"]
        assert all(r["tiers"]["evaluator"] == "e7" for r in b["by_run"])


def test_composed_rows_take_fresh_routes_on_the_two_offset_pad_boards_only():
    c, e6 = load(rows_e7.champ_file("dev-v2")), load("scoreboard/baselines/fr-keepout-v21-e6-dev-v2.json")
    old = {b["board"]: b for b in e6["boards"]}
    fresh = [b["board"] for b in c["boards"]
             if any(r["routed_sha256"] != o["routed_sha256"] for r, o in zip(b["by_run"], old[b["board"]]["by_run"]))]
    assert sorted(fresh) == sorted([PROG, BADGE]) == sorted(rows_e7.NAMED["dev-v2"])
    assert all(x["rows_fresh"] == sorted([PROG, BADGE]) and x["rows_scored_again"] == 54 for x in c["composed"])
    d1 = load(rows_e7.champ_file("dev-v1"))
    assert all(x["rows_fresh"] == [] and x["rows_scored_again"] == 97 for x in d1["composed"])


@pytest.mark.parametrize("label", LABELS)
def test_published_reference_is_a_rescore_of_the_e5_run(label):
    r, e5, e6 = load(rows_e7.ref_file(label)), load(rows_e5.ref_file(label)), load(
        f"scoreboard/baselines/freerouting-2.4.1-e6-{label}.json")
    assert r["status"].startswith("e7 re-score") and r["n_runs"] == 1 and "no run under e7" in r["runs_note"]
    assert "summary_sha256" not in r and "meta" not in r
    rs = r["rescore"]
    assert rs["evaluator"] == "e7" and rs["prune_cap"] == 200 and rs["routed_under"]["evaluator"] == "e5"
    assert rs["from_run_summary_sha256"] == e5["summary_sha256"] and rs["rows"] == len(r["boards"]) == rows_e7.SUITES[label][1]
    old, mid, moved = {b["board"]: b for b in e5["boards"]}, {b["board"]: b for b in e6["boards"]}, []
    for b in r["boards"]:
        o = old[b["board"]]
        assert b["input_sha256"] == o["input_sha256"] and b["routed_sha256"] == o["routed_sha256"]
        assert b["tiers"]["evaluator"] == "e7" and mid[b["board"]]["routed_sha256"] == b["routed_sha256"]
        keys = rows_e7.diff_keys(mid[b["board"]]["tiers"], b["tiers"])
        assert b["e6_row"] == {"equal": not keys, "keys_that_differ": keys}
        if keys:
            moved.append(b["board"])
    assert moved == [m["board"] for m in rs["rows_that_differ_from_the_e6_row"]]
    assert set(moved) <= set(rows_e7.NAMED[label]), "a reference row moved on a board without an offset pad"
    scored = [float(b["tiers"]["T2_legal_completion"] or 0.0) for b in r["boards"]]
    assert abs(statistics.fmean(scored) - r["aggregate"]["mean_T2"]) < 1e-9


def test_e6_to_e7_section_names_only_boards_of_the_request():
    j = load(rows_e7.REPORT_JSON)
    assert len(j["says"]) == 4 and len(j["checks_replaced"]) == 6
    for label in LABELS:
        x = j["suites"][label]["e6_to_e7"]
        assert x["named_by_the_request"] == rows_e7.NAMED[label] and len(x["runs"]) == 3
        for run in x["runs"]:
            assert run["rows"] == rows_e7.SUITES[label][1] and run["rows_that_differ"] == len(run["boards"])
            assert run["not_named_by_the_request"] == []
            assert {m["board"] for m in run["boards"]} <= set(rows_e7.NAMED[label])
    assert [r["rows_that_differ"] for r in j["suites"]["dev-v1"]["e6_to_e7"]["runs"]] == [0, 0, 0]
    text = (ROOT / rows_e7.REPORT).read_text()
    assert "## e6 to e7" in text and "## Checks replaced" in text and all(s in text for s in j["says"])


def test_champions_json_points_at_the_e7_rows():
    ch = load("scoreboard/champions.json")
    while ch.get("evaluator") != "e7":   # e9 block (pcb-it1r, 2026-10-16) on top: the e7 block is under "previous"
        ch = ch["previous"]
    assert ch["evaluator"] == "e7" and ch["release_commit"].startswith(rows_e7.RELEASE_COMMIT)
    assert ch["previous"]["evaluator"] == "e6" and ch["previous"]["previous"]["evaluator"] == "e5"
    assert ch["suites"]["smoke-v1"]["champion_evaluator"] == "e3" and "smoke-v1 is not touched" in ch["note"]
    assert "promote-fr-keepout-v21" in ch["decided_by"] and "pcb-cead" in ch["decided_by"]
    for label in LABELS:
        cs, old = ch["suites"][label], ch["previous"]["suites"][label]
        assert cs["champion"] == "fr-keepout@v21" == old["champion"] and cs["champion_router_commit"] == "f5d8428"
        assert cs["champion_evaluator"] == "e7" and old["champion_evaluator"] == "e6"
        assert "champion_run" not in cs and "reference_run" not in cs
        assert cs["previous_rows"]["champion_results"] == old["champion_results"]
        assert cs["champion_results"] == rows_e7.champ_file(label) and cs["reference_results"] == rows_e7.ref_file(label)
        text = (ROOT / cs["champion_results"]).read_bytes()
        assert hashlib.sha256(text).hexdigest() == cs["champion_results_sha256"]
        assert hashlib.sha256((ROOT / cs["reference_results"]).read_bytes()).hexdigest() == cs["reference_results_sha256"]
        c, noise = json.loads(text), load(cs["noise"])
        assert cs["noise"] == f"scoreboard/noise/e7-{label}.json" and cs["suite_sha256"] == c["suite_sha256"]
        assert cs["champion_mean_T2"] == {g: x["mean_T2"] for g, x in c["groups"].items()}
        assert cs["noise_floor"] == {g: x["noise_floor"] for g, x in noise["groups"].items()}
        assert cs["champion_runs_sha256"] == [x["summary_sha256"] for x in c["runs"]] and len(cs["champion_runs"]) == 3
    assert ch["suites"]["dev-v2"]["noise_floor"]["real"] == 0.005145
    assert ch["suites"]["dev-v2"]["champion_mean_T2"]["real"] == 0.951232
