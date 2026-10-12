"""pcb-jm6r: place-v2's files (rule B, 36 boards) are present, distinct from place-v1 and match their SUMS."""
import hashlib
import json
from pathlib import Path

import pytest

R = Path(__file__).resolve().parent.parent
MAN = R / "data/manifests"
OUT = R / "data/boards/placement"
FILES = ["input.kicad_pcb", "input.kicad_pro", "reference.kicad_pcb", "reference.kicad_pro", "fixed.json"]
M2 = json.load(open(MAN / "place-v2.json"))
M1 = json.load(open(MAN / "place-v1.json"))


def test_ids_unique_and_disjoint_from_v1():
    assert len(M2["ids"]) == 36 == M2["count"] == len(set(M2["ids"]))
    assert not set(M2["ids"]) & set(M1["ids"])


def test_no_shared_repository_with_v1():
    r1 = {b["repository"] for b in M1["boards"]}
    assert not {b["repository"] for b in M2["boards"]} & r1


def test_sums_cover_5_files_per_id():
    lines = (MAN / "place-v2.SHA256SUMS").read_text().splitlines()
    assert len(lines) == 180
    assert {x.split("  ", 1)[1] for x in lines} == {f"{i}/{f}" for i in M2["ids"] for f in FILES}


def test_hashes_verify():
    first = OUT / M2["ids"][0]
    if not first.exists():
        pytest.skip(f"{first} absent (data/boards is git-ignored; a worktree has no copy)")
    for x in (MAN / "place-v2.SHA256SUMS").read_text().splitlines():
        h, p = x.split("  ", 1)
        assert hashlib.sha256((OUT / p).read_bytes()).hexdigest() == h, p
