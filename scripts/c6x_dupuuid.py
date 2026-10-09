"""pcb-c6x step 3: duplicate footprint uuids in a KiCad file (T0 keys footprints by ref+uuid).
usage: c6x_dupuuid.py            -> check the 48 scored boards against T0 (input2)
       import: dups(path) -> (n_dup, n_fp)"""
import collections
import json
import re
import sys
from pathlib import Path

FP = re.compile(r'^\t\(footprint .*?\n(?:.*?\n)*?\t\t\(uuid "?([0-9a-fA-F-]+)', re.M)


def dups(path):
    t = Path(path).read_text()
    ids = []
    # footprint block = from "\t(footprint " to next "\n\t(" at depth 1; take its direct "\t\t(uuid"
    for blk in re.split(r"^\t\(footprint ", t, flags=re.M)[1:]:
        blk = re.split(r"^\t\((?!footprint)", blk, maxsplit=1, flags=re.M)[0]
        m = re.search(r'^\t\t\((?:uuid|tstamp) "?([0-9a-fA-F-]+)', blk, re.M)
        ids.append(m.group(1) if m else "none")
    c = collections.Counter(ids)
    return sum(v - 1 for v in c.values()), len(ids)


if __name__ == "__main__":
    R = Path("runs/builder/c6x")
    z = {o["board"]: o for o in json.load(open(R / "zero_uuid.json"))}
    mis = 0
    for b, o in z.items():
        d, n = dups(R / "b" / b / "input2.kicad_pcb")
        if (d > 0) == (not o["T0"]):
            continue
        mis += 1
        print("mismatch", b, d, n, o["T0"])
    print("mismatches", mis, "of", len(z))
