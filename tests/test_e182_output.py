"""E196: run-both main() must leave the picked arm's board (and its routed* files) at the output path."""
import subprocess
import sys

import router.fr_keepout.e182_both as m


def test_main_writes_output(tmp_path, monkeypatch):
    inp = tmp_path / "in" / "input.kicad_pcb"
    inp.parent.mkdir()
    inp.write_text("(kicad_pcb)")
    out = tmp_path / "run" / "routed.kicad_pcb"
    out.parent.mkdir()

    def fake_start(name, w, i, b, seed, flags, sdir=None):
        w.mkdir(parents=True, exist_ok=True)
        (w / "routed.kicad_pcb").write_text("board-" + name)
        (w / "routed.kicad_pro").write_text("pro-" + name)
        return subprocess.Popen([sys.executable, "-c", "pass"])

    monkeypatch.setattr(m, "_start", fake_start)
    monkeypatch.setattr(m, "key", lambda w, sdir=None: (0, 0.0, 0) if w.name == "v40" else (1, 0.0, 0))
    assert m.main([str(inp), str(out), "100", "0"]) == 0
    assert out.read_text() == "board-v40"
    assert (out.parent / "routed.kicad_pro").read_text() == "pro-v40"


def test_main_nonzero_without_arm(tmp_path, monkeypatch):
    inp = tmp_path / "input.kicad_pcb"
    inp.write_text("x")
    out = tmp_path / "run" / "routed.kicad_pcb"
    out.parent.mkdir()
    monkeypatch.setattr(m, "_start", lambda *a, **k: subprocess.Popen([sys.executable, "-c", "pass"]))
    assert m.main([str(inp), str(out), "100", "0"]) == 1
    assert not out.exists()
