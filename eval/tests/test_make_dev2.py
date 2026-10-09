"""eval/suites/make_dev2.py: dev-v2 selection (sources checked against manifest.jsonl and SHA256SUMS, no reference
solution, family = author repo, fixed footprint/pad input errors kept and recorded, other input errors excluded)
and the frozen dev-v2 manifest."""
import json
import re
import shutil
from pathlib import Path

import pytest

from eval import metrics
from eval.suites import build, make_dev2

FIX = Path(__file__).parent / "fixtures"
BOARD = FIX / "ecc83-pp.kicad_pcb"


def fake_data(d: Path, ids: list[str], guards=(), bad_sum: str | None = None) -> Path:
    """data/ layout of the dev-v2 builder list: boards/<id>/input.kicad_*, manifest.jsonl, dev-v2.json, SUMS."""
    rows, sums = [], []
    for i, bid in enumerate(ids):
        b = d / "boards" / bid
        b.mkdir(parents=True)
        shutil.copyfile(BOARD, b / "input.kicad_pcb")
        shutil.copyfile(BOARD.with_suffix(".kicad_pro"), b / "input.kicad_pro")
        h = build.sha256(b / "input.kicad_pcb")
        rows.append({"id": bid, "family": "pcbench", "level": "tierA", "license": "MIT",
                     "source_url": f"https://github.com/own{i}/repo{i}",
                     "author_repo": f"https://github.com/own{i}/repo{i}", "sha256_input": h})
        sums.append(f"{'0' * 64 if bid == bad_sum else h}  {bid}/input.kicad_pcb\n")
    (d / "manifest.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (d / "manifests").mkdir()
    (d / "manifests" / "dev-v2.json").write_text(json.dumps({"name": "dev-v2", "ids": ids, "guards": list(guards)}))
    (d / "manifests" / "dev-v2.SHA256SUMS").write_text("".join(sums))
    return d


def run(tmp_path, data):
    out = tmp_path / "dev-v2.json"
    return make_dev2.make(tmp_path / "cases", data=data, manifest_out=out), out


def test_keeps_board_without_reference_and_reproduces_byte_for_byte(tmp_path):
    data = fake_data(tmp_path / "data", ["b1"], guards=["b1"])
    m, out = run(tmp_path, data)
    assert [b["id"] for b in m["boards"]] == ["b1"] and m["excluded"] == []
    b = m["boards"][0]
    assert b["reference"] is False and b["family"] == "github:own0/repo0" and b["pool_role"] == "guard"
    assert m["suite"] == "dev-v2" and m["role"] == "dev" and m["evaluator"] == "e5"
    assert b["stats"]["input_errors"] == 0 and b["stats"]["copper_stripped"] == make_dev2.copper_count(BOARD)
    first = out.read_bytes()
    run(tmp_path, data)
    assert out.read_bytes() == first
    cs = build.materialize(out, tmp_path / "again")
    assert [c["id"] for c in cs] == ["b1"] and cs[0]["reference"] is None


def test_fixed_input_errors_kept_other_input_errors_excluded(tmp_path, monkeypatch):
    real = metrics.required_connections
    fake = {"a": {"courtyards_overlap": 2, "solder_mask_bridge": 3}, "b": {"invalid_outline": 1}}

    def req(p):
        r = real(p)
        t = fake.get(Path(p).parent.name)
        return r | {"input_errors": sum(t.values()), "input_error_types": t} if t else r

    monkeypatch.setattr(make_dev2.metrics, "required_connections", req)
    m, _ = run(tmp_path, fake_data(tmp_path / "data", ["a", "b"]))
    assert [b["id"] for b in m["boards"]] == ["a"]
    assert m["boards"][0]["stats"]["input_errors"] == 5
    assert m["boards"][0]["stats"]["input_error_types"] == fake["a"]
    assert [e["id"] for e in m["excluded"]] == ["b"] and "invalid_outline" in m["excluded"][0]["reason"]


def test_changed_source_or_sum_fails_closed(tmp_path):
    with pytest.raises(build.SuiteError, match="SHA256SUMS"):
        run(tmp_path, fake_data(tmp_path / "d1", ["a"], bad_sum="a"))


DEV2 = build.manifest_path("dev-v2")


@pytest.mark.skipif(not DEV2.exists(), reason="dev-v2 manifest not built yet")
def test_dev2_manifest_is_well_formed():
    m = build.load("dev-v2")
    ids = [b["id"] for b in m["boards"]]
    assert m["suite"] == "dev-v2" and m["role"] == "dev" and len(ids) >= 50 and len(set(ids)) == len(ids)
    assert m["budget"] == build.load("dev")["budget"]
    used = {b["family"] for s in ("smoke", "dev") for b in build.load(s)["boards"]}
    assert not {b["family"] for b in m["boards"]} & used
    hexd = re.compile(r"^[0-9a-f]{64}$")
    for b in m["boards"]:
        assert b["reference"] is False and b["family"].startswith("github:"), b["id"]
        assert set(b["stats"]["input_error_types"]) <= make_dev2.FIXED_INPUT_ERRORS, b["id"]
        assert b["stats"]["copper_stripped"] == 0, b["id"]
        for k in ("source_sha256", "reference_sha256", "input_sha256"):
            assert b[k][".kicad_pcb"] and all(hexd.match(h) for h in b[k].values()), (b["id"], k)
    assert all("invalid_outline" in e["reason"] for e in m["excluded"])


@pytest.mark.skipif(not DEV2.exists() or not all(Path(b["source"]).exists() for b in
                    (build.load("dev-v2")["boards"] if DEV2.exists() else [])), reason="dev-v2 sources not present")
def test_dev2_manifest_reproduces_from_scratch(tmp_path):
    cs = build.materialize("dev-v2", tmp_path / "dev-v2")
    assert len(cs) == len(build.load("dev-v2")["boards"]) and all(c["reference"] is None for c in cs)
