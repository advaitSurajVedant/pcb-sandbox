"""pcb-sw8s item 0: rebuild RX5808's fallback input from pcb-x0cy's rx1 fr-work and compare its copper with
rx1/keep/pre_fallback.kicad_pcb (multiset without uuids, same normalisation as fb_prefile_match.py).
usage: fb_reach_item0.py  -> prints one JSON line, details in runs/builder/fallback-reach/item0.json"""
import hashlib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
os.sched_setaffinity(0, set(range(8, 16)) | set(range(24, 32)))
import fb_reach_board as fb  # noqa: E402

UU = re.compile(r"\(uuid [^)]*\)|\(tstamp [^)]*\)")
KEYS = ("(segment", "(via", "(start", "(end", "(width", "(layer", "(net", "(size", "(drill", "(at")


def norm(p):
    ls = [UU.sub("", x).strip() for x in Path(p).read_text().splitlines()]
    return sorted(x for x in ls if x.startswith(KEYS))


def main():
    rx = ROOT / "runs/builder/route-repeat/rx1"
    rec = json.loads([x for x in (rx / "run.log").read_text().splitlines() if x.startswith("{")][-1])
    scratch = fb.OUT / "work" / "item0"
    scratch.mkdir(parents=True, exist_ok=True)
    built = fb.rebuild(rx, rec, scratch)
    a, b = norm(built["out"]), norm(rx / "keep/pre_fallback.kicad_pcb")
    w = fb.witness(built["out"], built["input"])
    d = Counter(a) - Counter(b), Counter(b) - Counter(a)
    res = {"rebuilt_lines": len(a), "pre_fallback_lines": len(b), "equal": a == b,
           "sha_rebuilt": hashlib.sha256("\n".join(a).encode()).hexdigest()[:12],
           "sha_pre": hashlib.sha256("\n".join(b).encode()).hexdigest()[:12],
           "only_rebuilt": sum(d[0].values()), "only_pre": sum(d[1].values()),
           "witness_drc": w, "record_before": rec["fallback"]["before"], "how": {k: v for k, v in built.items() if k not in ("out", "input")}}
    (fb.OUT / "item0.json").write_text(json.dumps(res, indent=1, default=str))
    print(json.dumps(res, default=str))


main()
