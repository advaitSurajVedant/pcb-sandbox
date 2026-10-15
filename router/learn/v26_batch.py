"""pcb-4mam: run scripts/v26_try.py over the 12 close + 5 clean boards; append JSON lines to the out file.
usage: v26_batch.py <out.jsonl> [router flags...]"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
out = Path(sys.argv[1])
flags = sys.argv[2:]
close = ["AVR-ZIF", "ESPLux", "NiMH", "USBtin", "bypass_crossmix", "cat-trainer", "esp-leipa", "nRF24",
         "OpenHardwareExG_Shield", "hm-mod-rpi-rtc", "ThinkerShield", "kitspace_trans_switch_volt_amp"]
rows = [ln.split("\t") for ln in (ROOT / "runs/builder/pcb-4mam/targets.tsv").read_text().splitlines()[1:]]
ids = [r[1] for r in rows if r[0] == "clean"][:5]
for c in close:
    ids += [r[1] for r in rows if c in r[1]][:1]
done = {json.loads(ln)["board"] for ln in out.read_text().splitlines()} if out.exists() else set()
for b in ids:
    if b in done:
        continue
    p = subprocess.run([sys.executable, str(ROOT / "scripts/v26_try.py"), b, "300"] + flags,
                       capture_output=True, text=True, cwd=ROOT)
    line = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    with open(out, "a") as f:
        f.write((line[-1] if line else json.dumps({"board": b, "error": p.stderr[-200:]})) + "\n")
