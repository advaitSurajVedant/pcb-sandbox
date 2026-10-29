"""E213: guided wires. The two-layer A* changes layer through a via where one layer is walled; a via is refused inside the
pin-row band; the hole rule is the larger of the board's and the pad's own (P8000's NPTH 4.25 mm)."""
import sys
from pathlib import Path

import numpy as np
import pytest

from unittest import mock  # noqa: E402

for _m in ("pcbnew", "scipy", "scipy.ndimage"):   # the search needs none of them: stub when absent (uv env has no pcbnew)
    try:
        __import__(_m)
    except ImportError:
        sys.modules[_m] = mock.MagicMock()
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "router" / "core"))
import guided as G  # noqa: E402


def run(nx, ny, wall0, via_ok_cols):
    m0 = np.zeros((nx, ny), bool)
    m1 = np.zeros((nx, ny), bool)
    m0[wall0, :] = True            # layer 0 walled at column wall0 over the full height
    mv = np.ones((nx, ny), bool)   # via refused everywhere ...
    mv[via_ok_cols, :] = False     # ... except these columns
    lane = np.zeros(nx * ny, np.float32)
    return G.astar([bytes(m0.ravel()), bytes(m1.ravel())], bytes(mv.ravel()), lane, (2, 5), (nx - 3, 5), [0], [0], nx, ny, 0.2, 3.0, 0.0)


@pytest.mark.parametrize("fn", ["c", "py"])
def test_via_move_crosses_wall(fn, monkeypatch):
    if fn == "py":
        monkeypatch.setattr(G, "_lib", lambda: False)
    path, why = run(40, 12, 20, list(range(6, 15)) + list(range(26, 35)))
    assert path is not None, why
    layers = [p[0] for p in path]
    assert layers[0] == 0 and layers[-1] == 0 and 1 in layers
    assert sum(1 for a, b in zip(layers, layers[1:]) if a != b) == 2     # one via down, one via back up


def test_via_refused_in_band(monkeypatch):
    monkeypatch.setattr(G, "_lib", lambda: False)
    path, why = run(40, 12, 20, [])   # no column allows a via: no path
    assert path is None and why == "no path"


def test_hole_rule_reads_pad_clearance():
    class C:
        hole_clr = 250000
    class Pad:
        def GetLocalClearance(self):
            return int(4.252 * G.MM)
    class Plain:
        def GetLocalClearance(self):
            return 0
    assert abs(G.hole_rule(C, Pad()) - 4.252) < 1e-6
    assert abs(G.hole_rule(C, Plain()) - 0.25) < 1e-6


def test_lane_cost_pulls_path(monkeypatch):
    monkeypatch.setattr(G, "_lib", lambda: False)
    nx, ny = 40, 16
    z = bytes(np.zeros(nx * ny, bool))
    lane = np.full((nx, ny), 5.0, np.float32)
    lane[:, 11] = 0.0                       # lane along row 11; start and goal on row 4
    path, why = G.astar([z, z], z, lane.ravel(), (2, 4), (nx - 3, 4), [0], [0], nx, ny, 0.2, 0.1, 1.0)
    assert path is not None, why
    assert max(abs(p[2] - 11) for p in path[len(path) // 3:2 * len(path) // 3]) <= 1
    path2, _ = G.astar([z, z], z, lane.ravel() * 0, (2, 4), (nx - 3, 4), [0], [0], nx, ny, 0.2, 0.1, 1.0)
    assert all(p[2] == 4 for p in path2)    # no lane cost: straight
