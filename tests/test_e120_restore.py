import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from router.learn.restore import env as E  # noqa: E402


def test_strip_nets_removes_only_listed_net_lines():
    txt = ("(kicad_pcb\n  (segment (start 0 0) (end 1 0) (width 0.2) (layer F.Cu) (net 3))\n"
           "  (segment (start 0 0) (end 1 0) (width 0.2) (layer F.Cu) (net 4))\n"
           "  (via (at 1 1) (size 0.6) (drill 0.3) (layers F.Cu B.Cu) (net 3))\n)\n")
    out, n = E.strip_nets(txt, {3})
    assert n == 2 and "(net 4)" in out and "(net 3)" not in out


def test_episode_candidates_sorted_and_restore(tmp_path):
    bid = "UCCBPCB_USB_CAN_CONVERTER_BASIC"
    raw, unr = E.paths(bid)
    if not (raw.exists() and unr.exists()):
        pytest.skip("fixture board not on disk")
    ep = E.Episode(bid, tmp_path, ratio=0.10, seed=1)
    assert ep.conns
    snap = ep.snapshot()
    cs = ep.candidates(ep.conns[0])
    assert cs and [c["cost"] for c in cs] == sorted(c["cost"] for c in cs) and len(cs) <= E.MAXC
    ep.commit(ep.conns[0], cs[0])
    assert ep.tracks
    ep.restore(snap)
    assert not ep.tracks and not ep.vias
    s, opens = ep.score("t")
    assert 0 <= s <= 1
