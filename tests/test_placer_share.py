"""pcb-0lqp: --required/--share-w weight nets of part pairs sharing >= 3 required connections. Synthetic dump."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from router.place import placer  # noqa: E402
from tests.test_placer_bsz import _dump  # noqa: E402


def test_share_from_required(tmp_path):
    f = tmp_path / "r.json"
    f.write_text(json.dumps({"groups": [["a|U1|1|0,0", "r|R1|1|0,0"], ["a|U1|2|0,0", "r|R1|2|0,0", "b|U2|1|0,0"]]}))
    s = placer.share_from_required(f)
    assert s["a"]["r"] == 2 and s["r"]["a"] == 2 and s["a"]["b"] == 1 and "x" not in s


def test_weights_only_for_tied_pairs():
    share = {"r": {"a": 3, "b": 2}, "a": {"r": 3}, "b": {"r": 2}}
    off = placer.Problem(_dump(), 1.0)
    assert all(w is None for w in off.wt)
    on = placer.Problem(_dump(), 1.0, share=share, share_w=4.0)
    byuuid = {p["uuid"]: w for p, w in zip(on.free, on.wt)}
    assert byuuid["r"] == {"N0": 4.0, "N1": 4.0}
    assert byuuid["a"] and byuuid["b"] is None
    same = placer.Problem(_dump(), 1.0, share=share, share_w=1.0)
    assert all(w is None for w in same.wt)
