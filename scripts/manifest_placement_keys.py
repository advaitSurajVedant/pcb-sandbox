"""pcb-aqg: add license and routable_nets to the family=placement lines of data/manifest.jsonl.

Both values are copied verbatim from ~/pcb-data/pcbench/index.tsv (columns license, nets), the record the 64 pcbench
role lines got theirs from (scripts/c6x_finalize.py; checked equal on 64 of 64). Keys go last; every other line is
written back byte-identical. A board missing from the index gets license "unknown" and no routable_nets.
usage: manifest_placement_keys.py [--dry]   Prints one JSON summary.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INDEX = Path.home() / "pcb-data/pcbench/index.tsv"


def index():
    out = {}
    for ln in INDEX.read_text().splitlines()[1:]:
        f = ln.split("\t")
        out[f[0]] = {"license": f[9], "routable_nets": int(f[3])}
    return out


def keys_for(board_id, idx=None):
    """{"license", "routable_nets"} for a placement id ("placement__<board>"), from the pcbench index."""
    idx = idx if idx is not None else index()
    r = idx.get(board_id.split("__", 1)[-1])
    return dict(r) if r else {"license": "unknown"}


def main(dry=False):
    p = ROOT / "data/manifest.jsonl"
    idx = index()
    out, changed, nolic = [], 0, 0
    for ln in p.read_text().splitlines(keepends=True):
        row = json.loads(ln) if ln.strip() else None
        if row and row.get("family") == "placement" and "license" not in row:
            row.update(keys_for(row["id"], idx))
            nolic += row["license"] in ("unknown", "none", "unclear")
            ln = json.dumps(row) + "\n"
            changed += 1
        out.append(ln)
    if not dry:
        p.write_text("".join(out))
    print(json.dumps({"changed": changed, "lines": len(out), "license_none_unclear_unknown": nolic, "dry": dry}))


if __name__ == "__main__":
    main("--dry" in sys.argv)
