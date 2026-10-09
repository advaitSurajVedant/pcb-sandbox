"""dev-v2 (pcb-c6x): the manifest, SHA256SUMS and data/boards agree. Skipped when the git-ignored boards are absent."""
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
M = ROOT / "data/manifests/dev-v2.json"


@pytest.mark.skipif(not M.exists() or not (ROOT / "data/boards/pcbench__4_digit_hex_display_4_digit_display").exists(),
                    reason="dev-v2 boards not present")
def test_dev_v2_consistent():
    m = json.loads(M.read_text())
    assert len(m["ids"]) >= 50
    lines = {}
    for ln in (ROOT / "data/manifests/dev-v2.SHA256SUMS").read_text().splitlines():
        sha, name = ln.split("  ")
        lines[name] = sha
    man = {}
    for x in (ROOT / "data/manifest.jsonl").read_text().splitlines():
        if x.strip():
            man[json.loads(x)["id"]] = json.loads(x)
    for i in m["ids"]:
        p = ROOT / "data/boards" / i / "input.kicad_pcb"
        sha = hashlib.sha256(p.read_bytes()).hexdigest()
        assert lines[f"{i}/input.kicad_pcb"] == sha == man[i]["sha256_input"]
