"""e6 (RFC comms/rfc/2026-10-10-prune-cap.md, option b): the legal-completion pruning cap is 200 rounds, not 30.

No KiCad: drc.run is stubbed to name one track per round, the way KiCad peels a dangling run a piece at a time
(pcb-bmg: 32, 69 and 46 rounds on three dev-v2 rows that e5 scored as errors).
"""
from __future__ import annotations

import pytest

from eval import compare, drc, geom, metrics, sexpr

BOARD = """(kicad_pcb (version 20241229) (generator "pcbnew")
 (layers (0 "F.Cu" signal) (2 "B.Cu" signal) (25 "Edge.Cuts" user))
 (net 0 "") (net 1 "A")
 (gr_rect (start 0 0) (end 300 30) (layer "Edge.Cuts"))
 %s)"""
NEED = 4  # required connections of the stubbed board


def seg(i, y, u):
    return f'(segment (start {i + 1} {y}) (end {i + 2} {y}) (width 0.2) (layer "F.Cu") (net 1) (uuid "{u}"))'


def stub_run(board, **_):
    """drc.run: each good-* track completes one of NEED connections; of the dangling-* run only its end is named."""
    uuids = [geom.uuid_of(c) or "" for c in geom.copper(sexpr.parse_file(board))]
    end = sorted(u for u in uuids if u.startswith("dangling-"))[-1:]
    report = {"kicad_version": "stub",
              "violations": [{"type": "track_dangling", "severity": "error", "items": [{"uuid": u}]} for u in end],
              "unconnected_items": [{"type": "unconnected_items", "severity": "error"}]
              * (NEED - sum(u.startswith("good-") for u in uuids))}
    return drc.summarize(report) | {"runtime_s": 0.0, "ignored_rules": [], "report": report}


@pytest.fixture
def tiers_of(tmp_path, monkeypatch):
    """tiers_of(dangling) -> metrics.tiers of a board with 3 good tracks and a dangling run of that many pieces."""
    monkeypatch.setattr(drc, "run", stub_run)
    monkeypatch.setattr(metrics, "_required_cache", {})  # the stub's count must not reach other tests

    def make(dangling):
        inp, rtd = tmp_path / "input.kicad_pcb", tmp_path / "routed.kicad_pcb"
        inp.write_text(BOARD % "")
        rtd.write_text(BOARD % "\n ".join([seg(i, 20, f"good-{i}") for i in range(3)]
                                          + [seg(i, 10, f"dangling-{i:03d}") for i in range(dangling)]))
        return metrics.tiers(inp, rtd)
    return make


def test_board_that_needs_40_rounds_gets_its_t2(tiers_of):
    r = tiers_of(40)
    d = r["detail"]
    assert (d["prune_rounds"], d["deleted_copper"], d["required"], d["unconnected_legal"]) == (40, 40, NEED, 1)
    assert r["T2_legal_completion"] == 0.75 and r["flags"] == ["T2", "T3"]
    assert (r["T0_integrity_ok"], r["T1_shorts"], r["T3_drc_errors"]) == (True, 0, 1)  # dangling copper stays in T3


def test_board_past_the_cap_is_still_the_error_row(tiers_of):
    assert metrics.MAX_PRUNE_ROUNDS == 200  # the cap eval/PROTOCOL.md names
    r = tiers_of(metrics.MAX_PRUNE_ROUNDS + 1)
    assert r["flags"] == ["error"] and r["clean_pass"] is False
    assert r["detail"]["error"] == "DRCError: legal-completion pruning did not converge"
    assert (r["T1_shorts"], r["T2_legal_completion"], r["T3_drc_errors"]) == (None, None, None)
    assert r["T0_integrity_ok"] is True and "prune_rounds" not in r["detail"]  # as the e5 rows: integrity passed
    agg = compare.aggregate([{"board": "b", "seed": 0, "tiers": r}])
    assert agg["T0_failures"] == 1 and agg["mean_T2"] == 0.0  # fail closed: a T0 failure with T2 = 0
