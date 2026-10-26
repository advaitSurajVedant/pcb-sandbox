"""E111: a shifted wire bends around another net's via (BUNDLE_SHIFT_VIAS=1)."""
import math

import pytest

pcbnew = pytest.importorskip("pcbnew")
from router.bundle_finish import shift as sh

MM = 1000000


def _board(via_y):
    b = pcbnew.BOARD()
    for n in ("A", "B"):
        ni = pcbnew.NETINFO_ITEM(b, n)
        b.Add(ni)
    na, nb = b.FindNet("A"), b.FindNet("B")
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(pcbnew.VECTOR2I(0, 0)); t.SetEnd(pcbnew.VECTOR2I(20 * MM, 0))
    t.SetLayer(pcbnew.F_Cu); t.SetWidth(200000); t.SetNet(na)
    b.Add(t)
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(pcbnew.VECTOR2I(10 * MM, int(via_y * MM))); v.SetNet(nb); v.SetWidth(600000); v.SetDrill(300000)
    b.Add(v)
    return b, t


def _min_gap(b, t0):
    v = [x for x in b.GetTracks() if x.GetClass() == "PCB_VIA"][0]
    best = 1e18
    for x in b.GetTracks():
        if x.GetClass() != "PCB_TRACK":
            continue
        a, e = x.GetStart(), x.GetEnd()
        dx, dy = e.x - a.x, e.y - a.y
        L2 = dx * dx + dy * dy
        u = 0 if L2 == 0 else max(0, min(1, ((v.GetPosition().x - a.x) * dx + (v.GetPosition().y - a.y) * dy) / L2))
        best = min(best, math.hypot(v.GetPosition().x - a.x - u * dx, v.GetPosition().y - a.y - u * dy) - x.GetWidth() / 2 - 300000)
    return best


def test_jog_around_via(monkeypatch):
    monkeypatch.setenv("BUNDLE_SHIFT_VIAS", "1")
    sh.STATS.update(jogged=0, shrunk=0, skipped=0)
    b, t = _board(0.6)           # shift by +0.5 lands the wire 0.1 from the via centre
    n = sh.shift_bundle(b, [t.m_Uuid.AsString()], 0.5, 1)
    assert n == 1 and sh.STATS["jogged"] == 1
    assert _min_gap(b, t) >= 0.15 * MM
