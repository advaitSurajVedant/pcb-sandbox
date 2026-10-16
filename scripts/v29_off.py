"""control: fr-keepout without --fr-ripup on given boards, seed 1; prints open/clean (informational)."""
import json
import os
import subprocess
import sys
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
sys.path.insert(0, ".")
from eval import metrics  # noqa: E402

for bid in sys.argv[1:]:
    src = Path("runs/builder/pcb-ykr5/step1/cases") / bid / "input.kicad_pcb"
    d = Path("runs/builder/fr-keepout-v29") / bid / "off1"
    d.mkdir(parents=True, exist_ok=True)
    out = d / "routed.kicad_pcb"
    subprocess.run([sys.executable, "-m", "router.fr_keepout", str(src), str(out), "300", "1"],
                   capture_output=True)
    for ext in (".kicad_pro", ".kicad_dru"):
        if not out.with_suffix(ext).exists() and src.with_suffix(ext).exists():
            out.with_suffix(ext).write_bytes(src.with_suffix(ext).read_bytes())
    t = metrics.tiers(src, out, reference=None)
    rj = t["detail"].get("required_joins") or {}
    print(json.dumps({"board": bid, "open": rj.get("suite_nets", 0) - rj.get("made", 0),
                      "errors": t["T3_drc_errors"], "clean": t["clean_pass"]}))
