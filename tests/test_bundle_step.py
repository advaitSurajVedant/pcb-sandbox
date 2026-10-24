import time
from router.fr_keepout import bundle_step as bs


def test_clean_board_finisher_not_called(tmp_path, monkeypatch):
    out = tmp_path / "routed.kicad_pcb"
    out.write_text("(kicad_pcb)")
    before = out.read_bytes()
    monkeypatch.setattr(bs, "_opens", lambda o, i: 0)
    monkeypatch.setattr(bs, "_run", lambda *a: (_ for _ in ()).throw(AssertionError("called")))
    info = bs.finish_after(out, tmp_path / "in.kicad_pcb", time.monotonic(), 560)
    assert info["reason"] == "clean" and out.read_bytes() == before


def test_deadline_kills_and_keeps_board(tmp_path, monkeypatch):
    out = tmp_path / "routed.kicad_pcb"
    out.write_text("(kicad_pcb)")
    before = out.read_bytes()
    monkeypatch.setattr(bs, "_opens", lambda o, i: 1)
    monkeypatch.setattr(bs, "MIN_LEFT_S", 1.0)
    monkeypatch.setattr(bs, "END_MARGIN_S", 0.0)   # deadline = start + 5 s
    t = time.monotonic()
    info = bs.finish_after(out, tmp_path / "in.kicad_pcb", t, 5.0)   # board file is not a real board: finisher stalls or errors
    assert time.monotonic() - t < 8.0 and out.read_bytes() == before
    assert info["reason"] in ("timeout", "error") and info["acted"] == 0


def test_chain_flag_off_by_default():
    # E067: without --bundle-finish-chain the finisher gets no BUNDLE_CHAIN, so it behaves as v1
    assert bs.CHAIN is False
