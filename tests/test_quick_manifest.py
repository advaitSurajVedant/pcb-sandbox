import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_quick_manifest_boards_exist():
    m = json.load(open(ROOT / "data/manifests/quick.json"))
    assert len(m["boards"]) == 10 and m["budget_s"] <= 240
    dev2 = set(json.load(open(ROOT / "data/manifests/dev-v2.json"))["ids"])
    for b in m["boards"]:
        if b["src"] == "dev-v2":
            assert b["id"] in dev2
