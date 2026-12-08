"""E601 offline test: stubbed route with the stored Driverino results (no routing, no machine load)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e601_fallback_launch as F  # noqa: E402

OPENS = {"v4-spread2": 4, "icm4": 0, "spread3": 9, "spread0": 8}
LOG = {"returned": "v4-spread2", "trials": [
    {"setting": "v4-spread2", "sha256": "a6d8ef42" + "0" * 56, "value": [0, 4, 0]},
    {"setting": "spread3", "sha256": "bfc18eaa" + "0" * 56, "value": [0, 9, 1]},
    {"setting": "spread0", "sha256": "b950aa84" + "0" * 56, "value": [0, 8, 0]},
    {"setting": "icm4", "sha256": "c22f1037" + "0" * 56, "value": [0, 7, 3]}]}


def run(tmp_path, fallback, opens=OPENS):
    for e in LOG["trials"]:
        d = tmp_path / F.WORKDIR.get(e["setting"], e["setting"])
        d.mkdir(exist_ok=True)
        (d / "placed.kicad_pcb").write_text("x")
    calls, rows = [], []

    def route(board, name, run, d):
        calls.append(name)
        return {"opens": opens[name], "shorts": 0, "drc": 0, "route_s": 100, "router": "fr-keepout-v74"}
    kept, rs = F.fallback_route("b", 0, tmp_path / "v4-spread2", LOG, tmp_path, route, rows.append, fallback)
    return calls, kept, rs, rows


def test_fallback_keeps_icm4(tmp_path):
    calls, kept, rs, rows = run(tmp_path, True)
    assert calls == ["v4-spread2", "icm4"]   # trial order: icm4 (0,7,3) is the best of the others, and is clean
    assert kept["candidate"] == "icm4" and kept["kept"] and kept["fallback_fired"]
    assert [r["kept"] for r in rows] == [False, True]
    assert all(r["fallback_fired"] for r in rows) and rows[1]["layout_sha"] == "c22f1037"
    assert rows[0]["trial_value"] == [0, 4, 0]


def test_none_clean_keeps_best(tmp_path):
    o = dict(OPENS, icm4=3)
    calls, kept, rs, rows = run(tmp_path, True, o)
    assert calls == ["v4-spread2", "icm4", "spread0", "spread3"]
    assert kept["candidate"] == "icm4" and sum(r["kept"] for r in rows) == 1


def test_clean_pick_stops(tmp_path):
    calls, kept, rs, rows = run(tmp_path, True, dict(OPENS, **{"v4-spread2": 0}))
    assert calls == ["v4-spread2"] and not kept["fallback_fired"]


def test_switch_off_routes_pick_only(tmp_path):
    calls, kept, rs, rows = run(tmp_path, False)
    assert calls == ["v4-spread2"] and not kept["fallback_fired"] and kept["kept"]
    assert len(rows) == 1 and F.FALLBACK is False
