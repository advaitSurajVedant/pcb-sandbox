import shutil
import stat
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from router.fr_keepout import __main__ as m  # noqa: E402

BOARD = ROOT / "runs/suites/smoke/carte_test/input.kicad_pcb"


def test_missing_session_keeps_board(tmp_path, monkeypatch):
    fake = tmp_path / "fakefr"
    fake.write_text("#!/bin/sh\necho 'pass 4 done'\nexit 0\n")
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setattr(m.base, "FREEROUTING", fake)
    inp = tmp_path / "in.kicad_pcb"
    shutil.copyfile(BOARD, inp)
    out = tmp_path / "out.kicad_pcb"
    info = m._route(inp, out, 120.0, 0)
    assert out.exists() and out.stat().st_size > 0
    assert info["output"].startswith("no session")
    assert "jvm_heap" in info and "no_session_first" in info
