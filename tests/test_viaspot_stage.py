import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
BOARD = ROOT / "runs/eval/fr-keepout@v40-e14-c2/dev-v2-rs2/pcbench__kitspace_PSLab/s0"
E228 = ROOT / "runs/builder/e228/use/kitspace_PSLab-model.json"


@pytest.mark.skipif(not (BOARD / "routed.kicad_pcb").exists() or not E228.exists(), reason="saved v40 PSLab board missing")
def test_stage_sites_equal_e228_model_arm(tmp_path):
    from router.learn.viaspot import stage
    opens = stage.via_opens(BOARD / "routed.kicad_pcb", BOARD / "input.kicad_pcb")
    sites = stage.model_sites(BOARD / "routed.kicad_pcb", BOARD / "input.kicad_pcb", opens)
    ref = json.loads(E228.read_text())["sites"]
    key = lambda s: (s["net"], round(s["x"], 3), round(s["y"], 3))  # noqa: E731
    assert sorted(map(key, sites)) == sorted(map(key, ref))
    _, offered, dropped = stage.write_input(BOARD / "input.kicad_pcb", sites, tmp_path)
    assert offered + dropped == len(sites) and offered == 13 and dropped == 1  # E228's dry table: 13 offered, 1 dropped
