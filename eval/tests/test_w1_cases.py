"""eval.w1_cases and the readers on made-up w1 suites (pcb-n0h7 S6a; REVIEW c20261014-135129 R12 (a)): the w1
rule file and the neck file reach the folder of the input tiers() scores in run_suite, place_suite and e2e; a
changed byte, a missing neck file, a changed old manifest and a destination under eval/suites/ all fail."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from eval import e2e, place_suite, run_suite, w1_cases
from eval.suites import build

COPY = [sys.executable, "-c", "import shutil, sys; shutil.copyfile(sys.argv[1], sys.argv[2])"]


def _write(p: Path, text: str) -> str:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text)
    return build.sha256(p)


def _w1(tmp: Path, old_man: Path, ids: list[str], files: dict[str, dict[str, str]]) -> Path:
    """A w1 folder: per board the new rule file and the neck file; the manifest lists every file of the case."""
    wdir = tmp / "w1" / "x-w1"
    boards = []
    for bid in ids:
        h = dict(files[bid])
        h["input.kicad_pro"] = _write(wdir / bid / "input.kicad_pro", '{"rules": "w1"}\n')
        h["input.necks.json"] = _write(wdir / bid / "input.necks.json", '{"neck_nets": []}\n')
        boards.append({"id": bid, "rule_file": "changed", "sha256": h})
    man = {"suite": "x-w1", "successor_of": {"suite": "x", "manifest": str(old_man), "sha256": build.sha256(old_man)},
           "boards": boards}
    _write(wdir / "x-w1.json", json.dumps(man))
    return wdir / "x-w1.json"


@pytest.fixture
def dev(tmp_path):
    """A dev-style old suite whose cases already sit in old_root (build.materialize reuses them, no KiCad)."""
    root = tmp_path / "old"
    src = tmp_path / "src" / "b1.kicad_pcb"
    _write(src, "(kicad_pcb source)\n")
    d = root / "b1"
    _write(d / "input.kicad_pcb", "(kicad_pcb input)\n")
    _write(d / "input.kicad_pro", '{"rules": "old"}\n')
    _write(d / "reference.kicad_pcb", "(kicad_pcb reference)\n")
    old = {"suite": "x", "budget": {"wall_s_per_board": 5}, "boards": [{
        "id": "b1", "source": str(src), "source_sha256": build.file_hashes(src),
        "input_sha256": build.file_hashes(d / "input.kicad_pcb"),
        "reference_sha256": build.file_hashes(d / "reference.kicad_pcb")}]}
    old_man = tmp_path / "x.json"
    _write(old_man, json.dumps(old))
    files = {"b1": {n: build.sha256(d / n) for n in ("input.kicad_pcb", "reference.kicad_pcb")}}
    return {"w1": _w1(tmp_path, old_man, ["b1"], files), "old_root": root, "dest": tmp_path / "runs" / "x-w1",
            "old_man": old_man}


def test_cases_put_the_w1_files_over_the_old_case(dev):
    cs = w1_cases.cases(dev["w1"], dev["dest"], dev["old_root"])
    inp = Path(cs[0]["input"])
    assert cs[0]["w1"] and inp.parent == dev["dest"].resolve() / "b1"
    assert (inp.parent / "input.kicad_pro").read_text() == '{"rules": "w1"}\n'
    assert inp.with_suffix(".necks.json").is_file()
    assert (dev["old_root"] / "b1" / "input.kicad_pro").read_text() == '{"rules": "old"}\n'  # old case untouched


def test_one_changed_byte_in_a_w1_file_fails(dev):
    p = dev["w1"].parent / "b1" / "input.kicad_pro"
    p.write_text(p.read_text().replace("w1", "w2"))
    with pytest.raises(w1_cases.W1Error, match="sha256"):
        w1_cases.cases(dev["w1"], dev["dest"], dev["old_root"])


def test_a_missing_neck_file_fails(dev):
    (dev["w1"].parent / "b1" / "input.necks.json").unlink()
    with pytest.raises(w1_cases.W1Error, match="input.necks.json"):
        w1_cases.cases(dev["w1"], dev["dest"], dev["old_root"])
    man = json.loads(dev["w1"].read_text())
    del man["boards"][0]["sha256"]["input.necks.json"]
    dev["w1"].write_text(json.dumps(man))
    with pytest.raises(w1_cases.W1Error, match="no input.necks.json listed"):
        w1_cases.load(dev["w1"])


def test_a_changed_old_manifest_fails(dev):
    dev["old_man"].write_text(dev["old_man"].read_text() + " ")
    with pytest.raises(w1_cases.W1Error, match="old manifest"):
        w1_cases.cases(dev["w1"], dev["dest"], dev["old_root"])


def test_a_destination_under_eval_suites_is_refused(dev):
    bad = w1_cases.SUITES / "w1" / "x-w1-built"
    with pytest.raises(w1_cases.W1Error, match="refused"):
        w1_cases.cases(dev["w1"], bad, dev["old_root"])
    with pytest.raises(w1_cases.W1Error, match="refused"):
        w1_cases.place_view(dev["w1"], dev["old_root"], w1_cases.SUITES)
    assert not bad.exists()


def test_run_suite_scores_the_input_beside_its_w1_files(dev, tmp_path, monkeypatch):
    seen = []
    monkeypatch.setattr(run_suite.metrics, "tiers", lambda src, out, **k: seen.append((Path(src), Path(out))) or
                        {"detail": {}})
    case = w1_cases.cases(dev["w1"], dev["dest"], dev["old_root"])[0]
    spec = {"id": "t", "command": COPY + ["{input}", "{output}"]}
    run_suite.run_one(spec, case, 0, 30.0, tmp_path / "out")
    src, out = seen[0]
    assert src.with_suffix(".necks.json").is_file() and src.with_suffix(".kicad_pro").read_text() == '{"rules": "w1"}\n'
    assert (out.parent / "input.necks.json").is_file()  # copied with the board the candidate gets
    Path(case["input"]).with_suffix(".necks.json").unlink()
    with pytest.raises(w1_cases.W1Error):
        run_suite.run_one(spec, case, 0, 30.0, tmp_path / "out")


@pytest.fixture
def place(tmp_path):
    root = tmp_path / "boards"
    d = root / "b1"
    names = {"input.kicad_pcb": "(kicad_pcb input)\n", "fixed.json": "{}\n", "reference.kicad_pcb": "(kicad_pcb r)\n",
             "input.kicad_pro": '{"rules": "old"}\n'}
    files = {"b1": {n: _write(d / n, t) for n, t in names.items() if n != "input.kicad_pro"}}
    old_man = tmp_path / "x.json"
    _write(old_man, json.dumps({"name": "x", "ids": ["b1"], "boards": [{"id": "b1", "free": 2}]}))
    return {"w1": _w1(tmp_path, old_man, ["b1"], files), "old_root": root, "dest": tmp_path / "runs" / "x-w1"}


def test_place_suite_reads_a_w1_suite_and_scores_beside_its_files(place, tmp_path):
    seen = []

    def score(inp, fixed, placed, work, pin=None, void_reason=None):
        seen.append(Path(placed))
        return {"P0_ok": True, "P0_reasons": [], "router": None, "tiers": e2e.void_tiers([], 1.0)}

    s = place_suite.run("t", "reference", place["w1"], place["old_root"], out_root=tmp_path / "eval", score_fn=score,
                        w1_root=place["dest"])
    assert s["suite"] == "x-w1" and s["n"] == 1
    assert seen[0].parent == place["dest"].resolve() / "b1" and (seen[0].parent / "input.necks.json").is_file()
    src = seen[0].parent
    work = tmp_path / "w"
    pl = place_suite.place(src, work, tmp_path, COPY + ["INPUT.kicad_pcb", "OUT.kicad_pcb"], 30.0)
    assert pl["status"] == "ok" and pl["placed"].with_suffix(".necks.json").is_file()
    assert pl["placed"].with_suffix(".kicad_pro").read_text() == '{"rules": "w1"}\n'


def test_e2e_puts_the_neck_file_beside_the_placed_board_it_scores(place, tmp_path, monkeypatch):
    _, root = w1_cases.place_view(place["w1"], place["old_root"], place["dest"])
    src = root / "b1"
    seen = []
    monkeypatch.setattr(e2e.placement, "check", lambda *a, **k: {"P0_ok": True, "reasons": []})
    monkeypatch.setattr(e2e, "placed_kinds", lambda *a, **k: None)
    monkeypatch.setattr(e2e.metrics, "tiers", lambda placed, routed, **k: seen.append(
        (Path(placed), Path(routed))) or {"detail": {}})

    def route(placed, work, pin):
        r = e2e.copy_board(Path(placed), work / "placed.kicad_pcb")
        out = work / "routed.kicad_pcb"
        out.write_bytes(r.read_bytes())
        return {"status": "ok", "wall_s": 0.1, "routed": out}

    e2e.score(src / "input.kicad_pcb", src / "fixed.json", src / "reference.kicad_pcb", tmp_path / "work",
              route_fn=route)
    placed, routed = seen[0]
    assert placed.with_suffix(".necks.json").is_file() and routed.with_suffix(".necks.json").is_file()
    assert (tmp_path / "work" / "placed.necks.json").is_file()  # copy_board carries it to the router's input
