import sys

sys.path.insert(0, "scripts")
import thin_pieces_place_v2 as t  # noqa: E402


def test_classes_made_up_board():
    assert t.classify_net([0.3, 0.15], 0.3, 0.3, 0.2, 1) == "NECK-OURS"
    assert t.classify_net([0.3, 0.15], 0.3, 0.3, 0.2, 2) == "NECK-DESIGNER"
    assert t.classify_net([0.15, 0.15], 0.3, 0.3, 0.2, 1) == "WHOLE-UNDER-BOARD"
    assert t.classify_net([0.25, 0.25], 0.75, 0.75, 0.2, 1) == "WHOLE-UNDER-NET"
    assert t.classify_net([0.25], 0.25, 0.2, 0.2, 1) is None
    assert t.classify_net([0.25, 0.25], 0.3, 0.2, 0.2, 1) == "WHOLE-LEGAL"


def test_words_and_stage():
    assert t.words({"WHOLE-UNDER-NET": 2}, {"grid-fallback": 5})[0] == "TARGET-1B-ONLY"
    assert t.words({}, {})[0] == "NO-TARGET"
    assert t.words({"NECK-OURS": 1}, {"a": 9, "b": 1}) == ("TARGET-EITHER", "ONE-STAGE")
    assert t.words({"NECK-OURS": 1}, {"a": 8, "b": 2})[1] == "MIXED"
    assert t.stage_of("x", set(), set(), "n", {"n"}) == "grid-fallback"
    assert abs(t.piece_len([(0, 0), (3, 4)]) - 5) < 1e-9
