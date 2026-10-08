"""eval/suites/make_dev.py: selection rule of the dev suite (deterministic build, 0 input errors, no duplicates,
families disjoint from smoke, source hashes from data/manifest.jsonl) and the frozen dev manifest."""
import json
import re
import shutil
from pathlib import Path

import pytest

from eval import sexpr
from eval.suites import build, make_dev

FIX = Path(__file__).parent / "fixtures"
BOARD = FIX / "ecc83-pp.kicad_pcb"


def fake_data(d: Path, boards: list[tuple[str, str, Path]], bad_sha: str | None = None) -> Path:
    """data/ layout with boards [(id, family, source)] split over the two candidate lists."""
    rows = []
    for bid, fam, src in boards:
        b = d / "boards" / bid
        b.mkdir(parents=True)
        shutil.copyfile(src, b / "reference.kicad_pcb")
        shutil.copyfile(src.with_suffix(".kicad_pro"), b / "reference.kicad_pro")
        sha = "0" * 64 if bid == bad_sha else build.sha256(b / "reference.kicad_pcb")
        rows.append({"id": bid, "family": fam, "level": "L2", "license": "GPL-2+", "source_url": f"test:{bid}",
                     "sha256_reference": sha})
    (d / "manifest.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (d / "manifests").mkdir()
    ids = [r["id"] for r in rows]
    (d / "manifests" / "synth-v0.json").write_text(json.dumps({"ids": ids[:1]}))
    (d / "manifests" / "github-v0.json").write_text(json.dumps({"ids": ids[1:]}))
    return d


def without_optional_properties(src: Path, dst: Path) -> Path:
    """Copy of src whose footprints keep only "Reference": KiCad re-adds the others with random uuids."""
    t = sexpr.parse_file(src)
    for fp in sexpr.children(t, "footprint"):
        fp[:] = [c for c in fp if not (sexpr.head(c) == "property" and str(c[1]) != "Reference")]
    dst.write_text(sexpr.dump(t) + "\n")
    shutil.copyfile(src.with_suffix(".kicad_pro"), dst.with_suffix(".kicad_pro"))
    return dst


def run(tmp_path, data, name="dev.json"):
    out = tmp_path / name
    return make_dev.make(tmp_path / "cases", data=data, manifest_out=out), out


def test_keeps_clean_board_and_reproduces_byte_for_byte(tmp_path):
    data = fake_data(tmp_path / "data", [("b1", "fam-x", BOARD)])
    m, out = run(tmp_path, data)
    assert [b["id"] for b in m["boards"]] == ["b1"] and m["excluded"] == []
    assert m["role"] == "dev" and m["budget"]["wall_s_per_board"] == build.load("smoke")["budget"]["wall_s_per_board"]
    first = out.read_bytes()
    run(tmp_path, data)
    assert out.read_bytes() == first
    cs = build.materialize(out, tmp_path / "again")
    assert [c["id"] for c in cs] == ["b1"]


def test_board_with_random_uuids_on_load_is_excluded(tmp_path):
    src = without_optional_properties(BOARD, tmp_path / "noprops.kicad_pcb")
    data = fake_data(tmp_path / "data", [("ok", "fam-x", BOARD), ("rnd", "fam-y", src)])
    m, _ = run(tmp_path, data)
    assert [b["id"] for b in m["boards"]] == ["ok"]
    assert [e["id"] for e in m["excluded"]] == ["rnd"] and "deterministic" in m["excluded"][0]["reason"]


def test_duplicate_input_is_excluded(tmp_path):
    data = fake_data(tmp_path / "data", [("a", "fam-x", BOARD), ("b", "fam-y", BOARD)])
    m, _ = run(tmp_path, data)
    assert [b["id"] for b in m["boards"]] == ["a"] and m["excluded"][0]["reason"] == "duplicate input of a"


def test_smoke_family_and_changed_source_fail_closed(tmp_path):
    with pytest.raises(build.SuiteError, match="smoke"):
        run(tmp_path, fake_data(tmp_path / "d1", [("a", "ecc83", BOARD)]))
    with pytest.raises(build.SuiteError, match="sha256_reference"):
        run(tmp_path, fake_data(tmp_path / "d2", [("a", "fam-x", BOARD)], bad_sha="a"))


DEV = build.manifest_path("dev")


@pytest.mark.skipif(not DEV.exists(), reason="dev manifest not built yet")
def test_dev_manifest_is_well_formed():
    m, smoke = build.load("dev"), build.load("smoke")
    ids = [b["id"] for b in m["boards"]]
    assert m["suite"] == "dev" and m["role"] == "dev" and len(ids) >= 20 and len(set(ids)) == len(ids)
    assert m["budget"] == smoke["budget"]
    assert not {b["family"] for b in m["boards"]} & {b["family"] for b in smoke["boards"]}
    hexd = re.compile(r"^[0-9a-f]{64}$")
    for b in m["boards"]:
        for k in ("source_sha256", "reference_sha256", "input_sha256"):
            assert b[k][".kicad_pcb"] and all(hexd.match(h) for h in b[k].values()), (b["id"], k)
        assert b["level"] in {"L0", "L1", "L2", "L3", "L4", "L5", "L6", "L7"}


@pytest.mark.skipif(not DEV.exists() or not all(Path(b["source"]).exists() for b in
                    (build.load("dev")["boards"] if DEV.exists() else [])), reason="dev sources not present")
def test_dev_manifest_reproduces_from_scratch(tmp_path):
    cs = build.materialize("dev", tmp_path / "dev")
    assert len(cs) == len(build.load("dev")["boards"])
