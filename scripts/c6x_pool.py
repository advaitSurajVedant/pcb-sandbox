"""pcb-c6x step 3: candidate pool = screened clean boards not yet sampled.
Resaves each twice (input2) and records duplicate footprint uuids -> runs/builder/c6x/pool.jsonl.
usage: c6x_pool.py [stats|check <n_workers>]"""
import collections
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
from c6x_dupuuid import dups  # noqa: E402
from eval import kicad_py  # noqa: E402

C = ROOT / "runs/builder/c6x"
scr = [json.loads(x) for x in (C / "screen.jsonl").read_text().splitlines()]
done = {json.loads(x)["board"] for x in (C / "sample.jsonl").read_text().splitlines()}
pool = [r for r in scr if r["input_errors"] == 0 and r["nets"] >= 4 and r["area_cm2"] > 2 and r["board"] not in done]


def check(r):
    b = r["board"]
    d = C / "b" / b
    d.mkdir(parents=True, exist_ok=True)
    raw, i1, i2 = d / "orig.kicad_pcb", d / "input.kicad_pcb", d / "input2.kicad_pcb"
    out = {"board": b, "tier": r["tier"], "author_repo": r["author_repo"]}
    try:
        if not i2.exists():
            shutil.copyfile(Path.home() / "pcb-data/pcbench" / b / "unrouted.kicad_pcb", raw)
            if not i1.exists():
                x = kicad_py.run("resave", str(raw), str(i1), timeout=150)
                if not (x.get("ok") and i1.exists()):
                    out["err"] = "resave1"
                    return out
            x = kicad_py.run("resave", str(i1), str(i2), timeout=150)
            if not (x.get("ok") and i2.exists()):
                out["err"] = "resave2"
                return out
            raw.unlink(missing_ok=True)
        out["dup"], out["fp"] = dups(i2)
    except Exception as e:
        out["err"] = str(e)[:100]
    return out


if sys.argv[1] == "stats":
    print(len(pool), dict(collections.Counter(r["tier"] for r in pool)), len({r["author_repo"] for r in pool}))
else:
    with ThreadPoolExecutor(int(sys.argv[2])) as ex, open(C / "pool.jsonl", "a") as f:
        for o in ex.map(check, pool):
            f.write(json.dumps(o) + "\n")
            f.flush()
