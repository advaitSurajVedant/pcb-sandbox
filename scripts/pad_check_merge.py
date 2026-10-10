"""pcb-bqd: merge runs/builder/placement-v2/pad_check.35.bak (35 old rows) with the 2 new rows in pad_check.jsonl."""
import os
from pathlib import Path

d = Path(__file__).resolve().parent.parent / "runs/builder/placement-v2"
new = (d / "pad_check.jsonl").read_text()
old = (d / "pad_check.35.bak").read_text()
(d / "pad_check.jsonl").write_text(old + new)
os.remove(d / "pad_check.35.bak")
print(len((old + new).splitlines()))
