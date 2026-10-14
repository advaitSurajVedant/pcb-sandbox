"""R23 (i) (REVIEW c20261014-145507): scoreboard/tools/tiers_rescore.py refuses, before tiers(), a board whose net
declarations include an unquoted name. Made-up boards, both ways: a quoted board passes; an unquoted copy is refused
with a message naming the board, and the child process stops before it copies the board or calls tiers()."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

from scoreboard.tools import tiers_rescore as R

ROOT = Path(__file__).resolve().parents[2]
QUOTED = '(kicad_pcb (version 20240108) (generator "pcbnew")\n  (net 0 "")\n  (net 1 "GND")\n  (net 2 "/SDA")\n)\n'
UNQUOTED = QUOTED.replace('(net 1 "GND")', "(net 1 GND)")


def _boards(tmp_path: Path) -> tuple[Path, Path]:
    q, u = tmp_path / "quoted.kicad_pcb", tmp_path / "unquoted.kicad_pcb"
    q.write_text(QUOTED)
    u.write_text(UNQUOTED)
    return q, u


def test_a_quoted_board_passes(tmp_path):
    q, _ = _boards(tmp_path)
    assert R.unquoted_nets(q) == []
    assert R.refuse_unquoted({"input": str(q), "routed": str(q)}) is None


def test_an_unquoted_copy_is_refused_naming_the_board(tmp_path):
    q, u = _boards(tmp_path)
    assert R.unquoted_nets(u) == ["GND"]
    for side, pair in (("routed", {"input": str(q), "routed": str(u)}),
                       ("input", {"input": str(u), "routed": str(q)})):
        why = R.refuse_unquoted(pair)
        assert why and f"the {side} board {u}" in why and "GND" in why


def test_the_child_refuses_before_tiers(tmp_path):
    q, u = _boards(tmp_path)
    wd = tmp_path / "pair"
    wd.mkdir()
    (wd / "pair.json").write_text(json.dumps({"name": "made-up", "input": str(q), "routed": str(u)}))
    core = str(min(os.sched_getaffinity(0)))
    r = subprocess.run([sys.executable, str(ROOT / "scoreboard/tools/tiers_rescore.py"), "--one",
                        str(wd / "pair.json"), "--cores", core], cwd=ROOT, capture_output=True, text=True,
                       timeout=120)
    assert r.returncode == 0, r.stderr[-500:]
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert str(u) in out["not_scored"] and "tiers" not in out
    assert not (wd / "routed.kicad_pcb").exists() and not (wd / "tiers-full.json").exists()
