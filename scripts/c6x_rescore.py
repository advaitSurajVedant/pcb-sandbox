"""pcb-c6x: rescore routed boards against a twice-resaved input (the first resave keeps KiCad 4 layer names, so T0 failed).
usage: c6x_rescore.py <shard> <nshards>  -> runs/builder/c6x/scored.jsonl"""
import fcntl
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from eval import kicad_py, metrics  # noqa: E402

shard, n = int(sys.argv[1]), int(sys.argv[2])
out = ROOT / "runs/builder/c6x/scored.jsonl"
done = {json.loads(ln)["board"] for ln in out.read_text().splitlines()} if out.exists() else set()
rows = [json.loads(ln) for ln in (ROOT / "runs/builder/c6x/sample.jsonl").read_text().splitlines()]
for i, r in enumerate(rows):
    b = r["board"]
    if i % n != shard or b in done or "err" in r:
        continue
    d = ROOT / "runs/builder/c6x/b" / b
    i2 = d / "input2.kicad_pcb"
    if not i2.exists():
        kicad_py.run("resave", str(d / "input.kicad_pcb"), str(i2), timeout=150)
    row = {"board": b}
    for name in ("fr", "v19"):
        try:
            t = metrics.tiers(i2, d / f"{name}.kicad_pcb", r[name]["s"])
            row[name] = {"s": r[name]["s"], "T0": t["T0_integrity_ok"], "T1": t["T1_shorts"], "T2": t["T2_legal_completion"],
                         "T3": t["T3_drc_errors"], "unconn": t["detail"].get("unconnected_legal"), "clean": t["clean_pass"]}
        except Exception as e:
            row[name] = {"err": str(e)[:120]}
    with open(out, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.write(json.dumps(row) + "\n")
