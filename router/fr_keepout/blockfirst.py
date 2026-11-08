"""E428: block-first stage order. Stage 1 routes only the nets whose pins all sit in one block (the split is data/blocks/<sha1 of the input>.json,
made by scripts/e428_split.py because pcbnew is not importable here); stage 2 routes every net with stage-1 copper in the DSN as normal wires."""
import hashlib
import json
import re
from pathlib import Path

DIR = Path(__file__).resolve().parents[2] / "data" / "blocks"


def key(inp) -> str:
    return hashlib.sha1(Path(inp).read_bytes()).hexdigest()[:16]


def load(inp):
    f = DIR / (key(inp) + ".json")
    return json.loads(f.read_text()) if f.exists() else None


def route_wiring(wiring: str) -> str:
    """Stage-1 wires/vias as ordinary (rip-up-able) copper instead of fixed."""
    return re.sub(r"\(type fix\)", "(type route)", wiring)
