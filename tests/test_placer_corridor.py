"""pcb-80j5 (placement-v9): flag off = today's placement byte for byte; stats do not move parts; room pass runs."""
import sys
from pathlib import Path

import pytest

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import placer  # noqa: E402

BID = "bee-light-measurement-matrix_bee-light-measurement-matrix"
D = R / "data/boards/placement" / BID
REQ = R / "eval/suites/rs/place-v2-rs" / BID / "input.required.json"


@pytest.mark.skipif(not (D / "input.kicad_pcb").exists() or not REQ.exists(), reason="board data absent")
def test_flag_off_identical_and_room_runs(tmp_path):
    a, b, c = (tmp_path / n for n in ("a.kicad_pcb", "b.kicad_pcb", "c.kicad_pcb"))
    inp, fx = str(D / "input.kicad_pcb"), str(D / "fixed.json")
    placer.place(inp, fx, str(a), budget_s=30)
    s = placer.place(inp, fx, str(b), budget_s=30, required=str(REQ), corridor_stats=True)
    assert a.read_bytes() == b.read_bytes()
    assert "placed_after" in s["corridor"]
    s2 = placer.place(inp, fx, str(c), budget_s=30, required=str(REQ), corridor_room=True)
    assert s2["ok"] and s2["corridor"]["placed_after"] >= s2["corridor"]["placed_before"]
