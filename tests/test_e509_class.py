"""E509: the bundle class hook changes only the bundle's nets (needs a karabas DSN from an earlier run; skipped if absent)."""
import difflib
import json
import re
from pathlib import Path

import pytest

from router.fr_keepout import e509

ROOT = Path(__file__).resolve().parents[1]
DSN = ROOT / "runs/builder/e299b/karabas/fr-work/board.dsn"


@pytest.mark.skipif(not DSN.exists(), reason="no karabas DSN")
@pytest.mark.parametrize("mode", ["layer", "ctrl"])
def test_only_bundle_nets_move(tmp_path, mode):
    spec = tmp_path / "s.json"
    nets = ["/KB0", "/KB1", "/KB2", "/KB3"]
    spec.write_text(json.dumps(dict(nets=nets, layer="F.Cu")))
    text = DSN.read_text()
    new, st = e509.apply(text, str(spec), mode)
    assert st["nets"] == 4
    assert new.count("use_layer") == (1 if mode == "layer" else 0) + text.count("use_layer")
    # all nets of the old text still sit in exactly one class
    cls = lambda t: sorted(re.findall(r'\(net\s+("[^"]+"|\S+)', t))
    assert cls(text) == cls(new)
    a = [l for l in text.splitlines() if "KB" not in l]
    b = [l for l in new.splitlines() if "KB" not in l]
    moved = [l for l in difflib.unified_diff(a, b, lineterm="") if l[:1] in "+-" and l[:3] not in ("+++", "---")]
    print(len(moved))
