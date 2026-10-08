"""Planted synthetic boards: determinism and DRC of reference/input (scripts/synth/planted.py)."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "synth"))
sys.path.insert(0, str(ROOT / "scripts"))
import planted  # noqa: E402


def test_deterministic(tmp_path):
    for lv in ("L0", "L1", "L2"):
        a, b = tmp_path / "a", tmp_path / "b"
        planted.write_board(lv, 5, a)
        planted.write_board(lv, 5, b)
        for f in ("reference.kicad_pcb", "input.kicad_pcb", "reference.kicad_pro", "input.kicad_pro"):
            assert (a / f"synth-{lv}-5" / f).read_bytes() == (b / f"synth-{lv}-5" / f).read_bytes()


@pytest.mark.parametrize("lv,seed", [(lv, s) for lv in ("L0", "L1", "L2") for s in (1, 7)])
def test_case_build_deterministic(tmp_path, lv, seed):
    """pcb-rkq: KiCad load+save of a synth board must give identical bytes on every build."""
    from eval.suites import build
    src = tmp_path / "src"
    planted.write_board(lv, seed, src)
    pcb = src / f"synth-{lv}-{seed}" / "reference.kicad_pcb"
    a, b = build.make_case(pcb, tmp_path / "a"), build.make_case(pcb, tmp_path / "b")
    assert a["reference_sha256"] == b["reference_sha256"]
    assert a["input_sha256"] == b["input_sha256"]


def _drc(pcb: Path) -> dict:
    out = pcb.with_suffix(".drc.json")
    subprocess.run([str(ROOT / "tools" / "kicad-cli"), "pcb", "drc", "--format", "json", "--severity-all",
                    "-o", str(out), str(pcb)], check=True, capture_output=True)
    return json.loads(out.read_text())


def _errors(r):
    return [v for v in r.get("violations", []) if v.get("severity") == "error"]


@pytest.mark.parametrize("level,planted_vias", [("L0", False), ("L1", False), ("L2", None), ("L3", None)])
def test_reference_and_input_drc(tmp_path, level, planted_vias):
    info = planted.write_board(level, 3, tmp_path)
    d = tmp_path / f"synth-{level}-3"
    ref = _drc(d / "reference.kicad_pcb")
    assert _errors(ref) == []
    assert ref.get("unconnected_items", []) == []
    text = (d / "input.kicad_pcb").read_text()
    assert "(segment" not in text and "(via" not in text
    inp = _drc(d / "input.kicad_pcb")
    assert len(inp.get("unconnected_items", [])) == info["connections"]
    if planted_vias is False:
        assert info["planted_vias"] == 0
