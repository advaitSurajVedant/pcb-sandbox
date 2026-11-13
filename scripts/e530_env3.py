import json
from pathlib import Path
R = Path(__file__).resolve().parents[1]
fs = {"REF": R / "runs/eval/fr-keepout@v70-e14-t1/dev-v2-rs2/pcbench__karabas-nano_karabas-nano-revB/s0/candidate.log",
      "E526": R / "runs/builder/e526/job/work/s0-notrunk/log.txt"}
for n, f in fs.items():
    for ln in open(f, errors="replace"):
        if '"router"' in ln:
            c = json.loads(ln.strip())
            for k in ("retry_final", "pour", "dangling", "e190", "output"):
                print(n, k, str(c.get(k))[:260])
for ln in open(R / "runs/eval/fr-keepout@v70-e14-t1/dev-v2-rs2/results.jsonl"):
    if "karabas" in ln[:400]:
        d = json.loads(ln)
        print({k: v for k, v in d.items() if not isinstance(v, (dict, list))})
        print(list(d))
