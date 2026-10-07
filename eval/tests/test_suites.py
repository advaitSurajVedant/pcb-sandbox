"""eval/suites: deterministic builds, hash checks that fail closed, KiCad-normalized inputs, the smoke manifest."""
import json
import re
import shutil
from pathlib import Path

import pytest

from eval import integrity, kicad_py, metrics
from eval.suites import build

FIX = Path(__file__).parent / "fixtures"
BOARD = FIX / "ecc83-pp.kicad_pcb"


def mini_manifest(d: Path, src: Path = BOARD, budget: float = 60, suite: str = "mini") -> Path:
    made = build.make_case(src, d / "_probe")
    m = {"suite": suite, "version": f"{suite}-v0", "role": "smoke", "budget": {"wall_s_per_board": budget},
         "boards": [{"id": "ecc83-pp", "level": "L2", "source": str(src), "source_sha256": build.file_hashes(src),
                     "reference_sha256": made["reference_sha256"], "input_sha256": made["input_sha256"],
                     "reference": True}]}
    p = d / f"{suite}.json"
    p.write_text(json.dumps(m))
    return p


def test_make_case_is_deterministic(tmp_path):
    a = build.make_case(BOARD, tmp_path / "a")
    b = build.make_case(BOARD, tmp_path / "b")
    assert a == b and set(a["input_sha256"]) == {".kicad_pcb", ".kicad_pro"}
    assert not (tmp_path / "a" / "reference.kicad_prl").exists()


def test_router_resave_changes_nothing_integrity_sees(tmp_path):
    """Inputs are KiCad-normalized: a router that loads and saves with pcbnew must not fail T0."""
    build.make_case(BOARD, tmp_path / "c")
    inp = tmp_path / "c" / "input.kicad_pcb"
    kicad_py.run("resave", inp, tmp_path / "c" / "resaved.kicad_pcb")
    r = integrity.compare(inp, tmp_path / "c" / "resaved.kicad_pcb")
    assert r["ok"], r["diffs"][:3]


def test_raw_demo_resave_is_not_integrity_clean(tmp_path):
    """Why normalization exists: KiCad 9.0.8 drops plotinvisibletext when saving the raw demo."""
    shutil.copyfile(BOARD, tmp_path / "raw.kicad_pcb")
    kicad_py.run("resave", tmp_path / "raw.kicad_pcb", tmp_path / "raw2.kicad_pcb")
    shutil.copyfile(tmp_path / "raw.kicad_pcb", tmp_path / "raw3.kicad_pcb")
    (tmp_path / "raw2.kicad_pro").unlink(missing_ok=True)
    r = integrity.compare(tmp_path / "raw3.kicad_pcb", tmp_path / "raw2.kicad_pcb")
    assert not r["ok"] and any("pcbplotparams" in str(d) for d in r["diffs"])


@pytest.mark.skipif(not Path("/usr/share/kicad/demos/custom_pads_test").exists(), reason="KiCad demos not installed")
def test_teardrop_zones_are_routing_copper_and_stripped(tmp_path):
    """custom_pads_test has 6 teardrop zones: they leak the reference routing and block Freerouting (planes)."""
    made = build.make_case(Path("/usr/share/kicad/demos/custom_pads_test/custom_pads_test.kicad_pcb"), tmp_path)
    from eval import sexpr
    zi = sexpr.children(sexpr.parse_file(tmp_path / "input.kicad_pcb"), "zone")
    zr = sexpr.children(sexpr.parse_file(tmp_path / "reference.kicad_pcb"), "zone")
    assert made["stats"]["teardrops_removed"] == 6 and not any(build.is_teardrop(z) for z in zi)
    assert len(zr) - len(zi) == 6 and made["stats"]["zones"] == len(zi)


def test_reference_is_a_clean_solution_and_is_detected_as_copy(tmp_path):
    build.make_case(BOARD, tmp_path / "c")
    inp, ref = tmp_path / "c" / "input.kicad_pcb", tmp_path / "c" / "reference.kicad_pcb"
    t = metrics.tiers(inp, ref, reference=ref)
    assert t["T0_integrity_ok"] and t["clean_pass"] and "copy" in t["flags"]


def test_materialize_verifies_and_rebuilds(tmp_path):
    p = mini_manifest(tmp_path)
    out = tmp_path / "out"
    cs = build.materialize(p, out)
    assert len(cs) == 1 and Path(cs[0]["input"]).exists() and cs[0]["reference"]
    Path(cs[0]["input"]).write_text("tampered")  # a damaged build is rebuilt, then verified
    cs2 = build.materialize(p, out)
    assert build.file_hashes(Path(cs2[0]["input"])) == json.loads(p.read_text())["boards"][0]["input_sha256"]


def test_materialize_fails_closed_on_changed_source_or_manifest(tmp_path):
    src = tmp_path / "src" / "ecc83-pp.kicad_pcb"
    src.parent.mkdir()
    shutil.copyfile(BOARD, src)
    shutil.copyfile(BOARD.with_suffix(".kicad_pro"), src.with_suffix(".kicad_pro"))
    p = mini_manifest(tmp_path, src)
    build.materialize(p, tmp_path / "out")
    src.write_text(src.read_text().replace("(thickness 1.6)", "(thickness 1.0)"))
    with pytest.raises(build.SuiteError, match="source"):
        build.materialize(p, tmp_path / "out")
    p2 = mini_manifest(tmp_path / "m2", BOARD)
    m = json.loads(p2.read_text())
    m["boards"][0]["input_sha256"][".kicad_pcb"] = "0" * 64
    p2.write_text(json.dumps(m))
    with pytest.raises(build.SuiteError, match="input"):
        build.materialize(p2, tmp_path / "out2")


def test_smoke_manifest_is_well_formed():
    m = build.load("smoke")
    ids = [b["id"] for b in m["boards"]]
    assert m["suite"] == "smoke" and m["role"] == "smoke" and len(ids) >= 10 and len(set(ids)) == len(ids)
    assert m["budget"]["wall_s_per_board"] > 0
    hexd = re.compile(r"^[0-9a-f]{64}$")
    for b in m["boards"]:
        for k in ("source_sha256", "reference_sha256", "input_sha256"):
            assert b[k][".kicad_pcb"] and all(hexd.match(h) for h in b[k].values()), (b["id"], k)
        assert b["level"] in {"L0", "L1", "L2", "L3", "L4", "L5", "L6", "L7"}


@pytest.mark.skipif(not Path("/usr/share/kicad/demos").exists(), reason="KiCad demos not installed")
def test_smoke_manifest_reproduces_from_scratch(tmp_path):
    cs = build.materialize("smoke", tmp_path / "smoke")
    assert len(cs) == len(build.load("smoke")["boards"])
