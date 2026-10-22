"""pcb-932l: scoreboard/tools/tidy_gain.py reads stored runs into eval.tidy.decide (the e12 rule; its own tests are
eval/tests/test_tidy.py): the reader uses the scorer's rule and frozen records, and its report shows every band."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scoreboard" / "tools"))
import tidy_gain  # noqa: E402
from eval import tidy  # noqa: E402


def test_the_reader_uses_the_scorers_rule_and_records():
    assert tidy_gain.tidy is tidy
    r = tidy_gain.records("dev-v2-rs2")
    assert len(r) == 56 and {v["band"] for v in r.values()} == set(tidy.BANDS)


def test_md_shows_every_band_and_number():
    rec = {"clean": True, "t0": True, "t1": 0, "nums": {k: 0.5 for k in tidy.KEYS}}
    bar = [{"a": rec, "b": rec}] * 3
    o = tidy.decide(bar, [{"a": rec, "b": rec}], {"a": {k: 0.4 for k in tidy.KEYS}, "b": {k: 0.4 for k in tidy.KEYS}},
                    {"a": "small", "b": "large"}, [0.9] * 3, [0.9])
    o |= {"ok": True, "suite": "s", "bar": ["x"], "cand": ["y"]}
    text = tidy_gain.md(o)
    assert o["verdict"] == "no" and text.count("| small |") == len(tidy.CHOSEN) == text.count("| large |")
