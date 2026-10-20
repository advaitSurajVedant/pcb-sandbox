"""Fast loop for --fr-regions: v34's registered command (+ --fr-regions unless --off), 300 s a board, each output
scored by the e9 scorer into one row of OUT.jsonl.
usage: uv run python -m router.fr_keepout.regions_fast OUT.jsonl --boards a,b [--workers N] [--off]
boards: substrings of the case folder names in runs/builder/pcb-ykr5/step1/cases. Informational only."""
import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CASES = Path("runs/builder/pcb-ykr5/step1/cases")


def main(argv):
    out_jsonl = Path(argv[0])
    boards, workers, off = [], 1, False
    a = list(argv[1:])
    while a:
        k = a.pop(0)
        if k == "--boards":
            boards = a.pop(0).split(",")
        elif k == "--workers":
            workers = int(a.pop(0))
        elif k == "--off":
            off = True
    from eval import metrics
    reg = json.load(open("router/candidates/fr-keepout.json"))
    root = out_jsonl.parent / (out_jsonl.stem + "_work")
    names = [next(x.name for x in sorted(CASES.iterdir()) if b in x.name) for b in boards]

    def one(b):
        src = CASES / b / "input.kicad_pcb"
        d = root / b
        d.mkdir(parents=True, exist_ok=True)
        out = d / "routed.kicad_pcb"
        fill = {"{input}": str(src), "{output}": str(out), "{budget_s}": "300", "{seed}": "0"}
        cmd = [fill.get(x, x) for x in reg["command"]] + ([] if off else ["--fr-regions"])
        t0 = time.time()
        p = subprocess.run(cmd, capture_output=True, text=True)
        (d / "log.txt").write_text((p.stdout or "")[-6000:] + (p.stderr or "")[-4000:])
        for ext in (".kicad_pro", ".kicad_dru"):
            if not out.with_suffix(ext).exists() and src.with_suffix(ext).exists():
                out.with_suffix(ext).write_bytes(src.with_suffix(ext).read_bytes())
        row = {"board": b, "regions": not off, "rc": p.returncode, "wall": round(time.time() - t0)}
        try:
            info = json.loads((p.stdout or "{}").strip().splitlines()[-1])
            row["regions_info"] = {k: v for k, v in (info.get("regions") or {}).items() if k != "log"}
        except Exception:
            pass
        try:
            txt = ""
            for fl in d.rglob("freerouting.log"):
                txt = fl.read_text()
            row["main_start_unrouted"] = next(iter(int(x) for x in re.findall(r"started.*?for (\d+) unrouted items", txt)), None)
            row["outside_bounds"] = txt.count("outside board bounds")
        except Exception:
            pass
        try:
            t = metrics.tiers(src, out, reference=None)
            rj = t["detail"].get("required_joins") or {}
            row.update(opens=rj.get("suite_nets", 0) - rj.get("made", 0), errors=t["T3_drc_errors"], clean=t["clean_pass"])
        except Exception as e:
            row["err"] = str(e)[:200]
        with open(out_jsonl, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(json.dumps(row)[:300], flush=True)

    with ThreadPoolExecutor(workers) as ex:
        list(ex.map(one, names))


if __name__ == "__main__":
    sys.path.insert(0, ".")
    main(sys.argv[1:])
