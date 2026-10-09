"""pcb-512: convert every candidate of runs/builder/place_cands.json into runs/builder/pl/BOARD/.

Prints one JSON summary; per-board results go to runs/builder/pl/convert.jsonl.
"""
import json
import sys
from pathlib import Path

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R))
from router.place import make_input as mi  # noqa: E402

POOL = Path.home() / "pcb-data/pcbench"


def main():
    cands = json.load(open(R / "runs/builder/place_cands.json"))["candidates"]
    out = R / "runs/builder/pl"
    ok = bad = 0
    with open(out / "convert.jsonl", "w") as log:
        for c in cands:
            b = c["board"]
            try:
                s = mi.convert(POOL / b / "unrouted.kicad_pcb", out / b)
                rec = {"board": b, "ok": True, **s}
                ok += 1
            except Exception as e:  # noqa: BLE001
                rec = {"board": b, "ok": False, "error": str(e)[:200]}
                bad += 1
            log.write(json.dumps(rec) + "\n")
            log.flush()
    print(json.dumps({"ok": ok, "failed": bad}))


if __name__ == "__main__":
    main()
