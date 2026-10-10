import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from eval import metrics, sexpr  # noqa: E402
from eval.suites import build  # noqa: E402
from strip_board import strip_board  # noqa: E402

SRC = Path("/usr/share/kicad/demos/ecc83/ecc83-pp.kicad_pcb")


def test_strip_keeps_parts_and_drops_copper(tmp_path):
    out = tmp_path / "in.kicad_pcb"
    info = strip_board(SRC, out)
    a, b = sexpr.parse_file(SRC), sexpr.parse_file(out)
    assert info["copper_removed"] > 0
    assert not [c for c in b if sexpr.head(c) in ("segment", "arc", "via")]
    sa, sb = build.stats(a), build.stats(b)
    keys = ("footprints", "pads", "nets")
    assert {k: sa[k] for k in keys} == {k: sb[k] for k in keys}
    assert metrics.required_connections(out)["required"] > 0  # unconnected items remain


def test_manifest_schema():
    m = ROOT / "data" / "manifest.jsonl"
    if not m.exists():
        return
    keys = {"id", "source_url", "license", "kicad_version", "sha256_input", "sha256_reference", "copper_layers",
            "routable_nets", "pads", "level", "family"}
    # lines with a role key (guard / informative pool candidates) carry no reference board or pad count; they carry
    # license and routable_nets, the 38 placement lines since pcb-aqg (a board with no license record would have
    # "unknown" and no routable_nets, so only license is asked of all of them)
    role_keys = {"id", "source_url", "kicad_version", "sha256_input", "copper_layers", "level", "family", "role",
                 "license"}
    for line in m.read_text().splitlines():
        row = json.loads(line)
        assert (role_keys if "role" in row else keys) <= row.keys()
