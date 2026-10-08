"""v17 (pcb-bi3): connection extraction from DRC unconnected_items and the grid A* on the synth-L2-1 N4 case."""
import json
import subprocess
from pathlib import Path

import pytest

from router.fr_keepout import fallback

ROOT = Path(__file__).resolve().parents[1]


def test_connections_takes_net_from_either_item():
    rep = {"unconnected_items": [
        {"items": [{"description": "Track [N4] on B.Cu, length 4.9 mm", "uuid": "a"},
                   {"description": "PTH pad 1 [N4] of U10", "uuid": "b"}]},
        {"items": [{"description": "Zone [GND] on F.Cu", "uuid": "c"}]},
        {"items": [{"description": "Pad 1 of U1", "uuid": "d"}, {"description": "Pad 2 [X] of U2", "uuid": "e"}]},
    ]}
    got = fallback.connections(rep)
    assert got[0] == ("N4", "a", "b")
    assert len(got) == 1 or got[1][0] == "X"


def test_gridroute_connects_n4(tmp_path):
    src = ROOT / "runs/builder/bi3/v16.kicad_pcb"
    if not src.exists():
        pytest.skip("v16 routed synth-L2-1 not in this checkout")
    from eval import drc, metrics
    inp = ROOT / "runs/builder/bi3/input.kicad_pcb"
    r = drc.run(src, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    net, ua, ub = fallback.connections(r["report"])[0]
    out = tmp_path / "o.kicad_pcb"
    p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(src), str(out), net, ua, ub,
                        "0.15", "0.15", "0.3", "30"], capture_output=True, text=True)
    assert json.loads(p.stdout.splitlines()[-1])["ok"]
    assert out.exists()


def test_batch_gate_bisects_and_keeps_good_half():
    # pairs 0-2 each improve the score by one, pair 3 adds a short: the full batch and the half holding 3 fail
    bad = {3}
    state = {"board": (), "cand": ()}

    def evaluate(sub):
        ids = tuple(sorted(set(state["board"]) | {p[0] for p in sub}))
        state["cand"] = ids
        return (1 if bad & set(ids) else 0, 10 - len(ids), 0)

    def commit():
        state["board"] = state["cand"]

    batch = [(i, "a", "b") for i in range(4)]
    best, acc = fallback.accept_batch(batch, evaluate, commit, (0, 10, 0))
    assert [p[0] for p in acc] == [0, 1, 2]
    assert best == (0, 7, 0)
    assert state["board"] == (0, 1, 2)


def test_batch_gate_nothing_routed():
    best, acc = fallback.accept_batch([(0, "a", "b")], lambda s: None, lambda: None, (0, 5, 0))
    assert acc == [] and best == (0, 5, 0)


def test_gridroute_uses_netclass_width_when_board_min_is_zero(tmp_path):
    """pcb-p60: board minimum 0 must not give 0 mm tracks; the netclass width (0.2) is used, floor 0.1."""
    src = ROOT / "runs/builder/bi3/v16.kicad_pcb"
    pro = ROOT / "runs/builder/bi3/input.kicad_pro"
    if not src.exists() or not pro.exists():
        pytest.skip("v16 routed synth-L2-1 not in this checkout")
    from eval import drc, metrics
    inp = ROOT / "runs/builder/bi3/input.kicad_pcb"
    r = drc.run(src, rules_from=inp, severity_overrides=metrics.POLICY, return_report=True)
    net, ua, ub = fallback.connections(r["report"])[0]
    b = tmp_path / "b.kicad_pcb"
    b.write_bytes(src.read_bytes())
    d = json.loads(pro.read_text())
    d["board"]["design_settings"]["rules"]["min_track_width"] = 0
    d["net_settings"]["classes"][0]["track_width"] = 0.2
    b.with_suffix(".kicad_pro").write_text(json.dumps(d))
    out = tmp_path / "o.kicad_pcb"
    p = subprocess.run(["/usr/bin/python3", str(fallback.GRIDROUTE), str(b), str(out), net, ua, ub,
                        "0", "0.15", "0.3", "30"], capture_output=True, text=True)
    res = json.loads(p.stdout.splitlines()[-1])
    assert res["ok"] and res["w_mm"] == 0.2
    new = set(__import__("re").findall(r"\(width ([\d.]+)\)", out.read_text())) - \
        set(__import__("re").findall(r"\(width ([\d.]+)\)", b.read_text()))
    assert "0" not in new and "0.0" not in new
