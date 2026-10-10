"""v21 (pcb-3yu): fallback.drop_named_own with a fake DRC (no KiCad)."""
from pathlib import Path

from eval import sexpr
from router.fr_keepout import fallback


def seg(u, x0, x1, net=1):
    return (f'  (segment (start {x0} 0) (end {x1} 0) (width 0.2) (layer "F.Cu") (net {net}) (uuid "{u}"))\n')


def board(path: Path, items: list[str]):
    path.write_text('(kicad_pcb (version 20240108) (generator "t")\n  (net 0 "")\n  (net 1 "A")\n  (net 2 "B")\n'
                    + "".join(items) + ")\n")
    return path


def names(path):
    return {str(sexpr.find(c, "uuid")[1]) for c in sexpr.parse_file(path) if sexpr.head(c) == "segment"}


def fake_drc(bad_fn):
    """Report naming (as error violations) the uuids bad_fn(present uuids) returns."""
    def run(path):
        present = names(path)
        return {"violations": [{"type": "track_dangling", "severity": "error", "items": [{"uuid": u}]}
                               for u in sorted(bad_fn(present))]}
    return run


def test_own_named_deleted_old_and_legal_stay(tmp_path):
    old = seg("old-1", 0, 1)
    b = board(tmp_path / "b.kicad_pcb", [old])
    before = fallback.copper_fps(b)
    board(b, [old, seg("own-ok", 2, 3), seg("own-bad", 4, 5), seg("own-bad2", 6, 7)])

    def bad(p):  # old-1 named too (not ours: stays); own-bad2 is named once own-bad is gone (cascade)
        out = {"old-1"} & p
        out |= {"own-bad"} & p or {"own-bad2"} & p
        return out

    info = fallback.drop_named_own(b, before, fake_drc(bad), deadline=1e18)
    assert names(b) == {"old-1", "own-ok"}
    assert info["deleted"] == 2 and info["rounds"] == 2 and not info["by_deadline"]


def test_nothing_own_is_untouched(tmp_path):
    b = board(tmp_path / "b.kicad_pcb", [seg("a", 0, 1)])
    info = fallback.drop_named_own(b, fallback.copper_fps(b), fake_drc(lambda p: p), deadline=1e18)
    assert info["own"] == 0 and names(b) == {"a"}


def test_deadline_drops_all_own_on_named_nets(tmp_path):
    b = board(tmp_path / "b.kicad_pcb", [seg("old", 0, 1)])
    before = fallback.copper_fps(b)
    board(b, [seg("old", 0, 1), seg("a1", 2, 3, net=1), seg("a2", 4, 5, net=1), seg("b1", 6, 7, net=2)])
    info = fallback.drop_named_own(b, before, fake_drc(lambda p: {"a1"} & p), deadline=0.0)
    assert names(b) == {"old", "b1"}
    assert info["by_deadline"] and info["deleted"] == 2
