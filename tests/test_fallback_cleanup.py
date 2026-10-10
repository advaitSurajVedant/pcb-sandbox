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
    assert info["deleted"] == 2 and info["rounds"] == 3 and info["checked"] and not info["by_deadline"]


def test_nothing_own_is_untouched(tmp_path):
    b = board(tmp_path / "b.kicad_pcb", [seg("a", 0, 1)])
    info = fallback.drop_named_own(b, fallback.copper_fps(b), fake_drc(lambda p: p), deadline=1e18)
    assert info["own"] == 0 and names(b) == {"a"}


def test_deadline_drops_all_own_unchecked(tmp_path):
    b = board(tmp_path / "b.kicad_pcb", [seg("old", 0, 1)])
    before = fallback.copper_fps(b)
    board(b, [seg("old", 0, 1), seg("a1", 2, 3, net=1), seg("a2", 4, 5, net=1), seg("b1", 6, 7, net=2)])
    calls = []

    def run(p):
        calls.append(1)
        return {"violations": []}

    info = fallback.drop_named_own(b, before, run, deadline=0.0, clock=lambda: 0.0, est_s=1.0)
    assert not calls                      # no DRC is started that would end after the deadline
    assert names(b) == {"old"}            # unchecked copper is gone, entry copper stays
    assert info["by_deadline"] and not info["checked"] and info["deleted"] == 3


def test_chain_of_40_ends_in_at_most_3_rounds(tmp_path):
    b = board(tmp_path / "b.kicad_pcb", [seg("old", 100, 101)])
    before = fallback.copper_fps(b)
    chain = [seg(f"c{i}", i, i + 1) for i in range(40)]            # one connection: items share endpoints
    legal = [seg("legal-1", 200, 201, net=2), seg("legal-2", 201, 202, net=2)]
    board(b, [seg("old", 100, 101)] + chain + legal)

    def bad(p):                            # each DRC names one end item of what is left of the chain
        left = sorted((u for u in p if u.startswith("c")), key=lambda u: int(u[1:]))
        return {left[-1]} if left else set()

    info = fallback.drop_named_own(b, before, fake_drc(bad), deadline=1e18)
    assert info["rounds"] <= 3 and info["checked"] and not info["by_deadline"]
    assert names(b) == {"old", "legal-1", "legal-2"}
    assert info["deleted"] == 40


def test_rounds_exhausted_removes_unchecked(tmp_path):
    b = board(tmp_path / "b.kicad_pcb", [seg("old", 100, 101)])
    before = fallback.copper_fps(b)
    board(b, [seg("old", 100, 101)] + [seg(f"s{i}", 10 * i, 10 * i + 1) for i in range(6)])

    def bad(p):                            # separate connections, one named per DRC: cannot finish in 3 DRCs
        left = sorted(u for u in p if u.startswith("s"))
        return {left[0]} if left else set()

    info = fallback.drop_named_own(b, before, fake_drc(bad), deadline=1e18)
    assert info["rounds"] == 3 and info["capped"] and not info["checked"]
    assert names(b) == {"old"}


def test_named_drop_leaves_no_own_copper_is_emptied_not_checked(tmp_path):
    b = board(tmp_path / "b.kicad_pcb", [seg("old", 100, 101)])
    before = fallback.copper_fps(b)
    board(b, [seg("old", 100, 101), seg("own-1", 0, 1), seg("own-2", 1, 2), seg("own-3", 5, 6)])

    info = fallback.drop_named_own(b, before, fake_drc(lambda p: {"own-1", "own-3"} & p), deadline=1e18)
    assert names(b) == {"old"}
    assert info["emptied"] and not info["checked"] and not info["capped"]
    assert info["deleted"] == 3 and info["groups"] == 2 and info["own"] == 3


def test_clean_first_round_is_checked_not_emptied(tmp_path):
    b = board(tmp_path / "b.kicad_pcb", [seg("old", 100, 101)])
    before = fallback.copper_fps(b)
    board(b, [seg("old", 100, 101), seg("own-1", 0, 1)])
    info = fallback.drop_named_own(b, before, fake_drc(lambda p: set()), deadline=1e18)
    assert info["checked"] and not info["emptied"] and info["deleted"] == 0 and info["groups"] == 1
