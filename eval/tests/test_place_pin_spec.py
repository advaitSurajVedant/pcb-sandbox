"""Pin release pin34 (eval/PROTOCOL.md section 11 "Pin move"; the lead's ruling option b, REVIEW c20261016-164638):
--pin-spec of eval.place_suite replaces the whole inner-router pin with a file's; without it the default (v21) is
untouched."""
import json

import pytest

from eval import e2e, place_suite

V34 = {"name": "fr-keepout v34", "commit": "3d4a87c3", "eval_commit": "ab2f80c", "budget_s": 300.0, "seed": 0,
       "command": ["uv", "run", "python", "-m", "router.fr_keepout", "{input}", "{output}", "{budget_s}", "{seed}",
                   "--grid-net-width", "--reroute-net-width", "--mask-clearance", "--grid-rules", "--fr-ripup",
                   "--grid-legal"]}


def _spec(tmp_path, **change):
    p = tmp_path / "pin.json"
    d = {k: v for k, v in {**V34, **change}.items() if v is not None}
    p.write_text(json.dumps(d))
    return p


def _main(monkeypatch, argv):
    seen = {}

    def fake_run(run_id, source, manifest, boards_root, commit, cmd, cap, pin, boards, jobs, cpus):
        seen["pin"] = pin
        return {"id": run_id}

    monkeypatch.setattr(place_suite, "run", fake_run)
    assert place_suite.main(argv) == 0
    return seen["pin"]


def test_the_default_pin_is_still_v21():
    assert e2e.INNER_ROUTER["name"] == "fr-keepout v21" and e2e.INNER_ROUTER["commit"] == "f5d8428"
    assert e2e.INNER_ROUTER["eval_commit"] == "cce1b7c" and e2e.INNER_ROUTER["command"][-1] == "{seed}"


def test_without_the_flag_main_passes_the_default_pin(monkeypatch, capsys):
    pin = _main(monkeypatch, ["r", "--source", "grid"])
    assert pin == e2e.INNER_ROUTER


def test_the_flag_replaces_the_whole_pin_switches_included(tmp_path, monkeypatch, capsys):
    pin = _main(monkeypatch, ["r", "--source", "grid", "--pin-spec", str(_spec(tmp_path))])
    assert pin == V34 and set(pin) == set(e2e.PIN_KEYS)
    merged = {**e2e.INNER_ROUTER, **pin}  # what place_suite.run does with it
    assert merged == V34 and merged["command"][-6:] == V34["command"][-6:]


@pytest.mark.parametrize("flag", [["--router-commit", "abc1234"], ["--eval-commit", "abc1234"],
                                  ["--budget-s", "100"], ["--seed", "1"]])
def test_the_flag_may_not_be_mixed_with_the_pin_switches(tmp_path, monkeypatch, capsys, flag):
    with pytest.raises(SystemExit):
        _main(monkeypatch, ["r", "--source", "grid", "--pin-spec", str(_spec(tmp_path)), *flag])


@pytest.mark.parametrize("change", [
    {"command": None}, {"extra": 1}, {"commit": "HEAD"}, {"commit": "3d4a"}, {"eval_commit": "zzzzzzz"},
    {"command": ["uv", "run", "python", "-m", "router.fr_keepout", "{output}"]}, {"command": "uv run x {input} {output}"},
    {"budget_s": 0}, {"budget_s": True}, {"seed": "0"}, {"seed": False}, {"name": ""}])
def test_a_bad_spec_is_refused(tmp_path, change):
    with pytest.raises(ValueError):
        place_suite.load_pin_spec(_spec(tmp_path, **change))


def test_a_bad_or_missing_spec_stops_main(tmp_path, monkeypatch, capsys):
    with pytest.raises(SystemExit):
        _main(monkeypatch, ["r", "--source", "grid", "--pin-spec", str(_spec(tmp_path, seed="0"))])
    with pytest.raises(SystemExit):
        _main(monkeypatch, ["r", "--source", "grid", "--pin-spec", str(tmp_path / "missing.json")])


def test_the_run_key_names_the_spec_pin_and_a_resume_under_the_default_is_refused(tmp_path):
    """run() writes the pin into meta.json's key; the same run id under another pin is refused. No board is
    selected (boards=[]), so no router runs."""
    try:
        place_suite.run("x", "grid", place_suite.MANIFEST, place_suite.BOARDS, pin=dict(V34), boards=[],
                        out_root=tmp_path, score_fn=lambda *a: {})
    except (ValueError, FileNotFoundError, KeyError) as e:
        pytest.skip(f"no place-v1 suite here: {e}")
    meta = json.loads(next(tmp_path.glob("x/*/meta.json")).read_text())
    assert meta["key"]["inner_router"] == V34
    with pytest.raises(ValueError, match="another run"):
        place_suite.run("x", "grid", place_suite.MANIFEST, place_suite.BOARDS, boards=[], out_root=tmp_path,
                        score_fn=lambda *a: {})
