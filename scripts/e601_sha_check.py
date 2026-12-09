"""Driverino candidate layout sha: E601 runs v the record's four (E599). Writes runs/e601/sha_check.md."""
import hashlib, json, glob, sys
from pathlib import Path
REC = {"v4-spread2": "a6d8ef42", "spread3": "bfc18eaa", "spread0": "b950aa84", "icm4": "c22f1037"}
WD = {"v4-spread2": "s0"}
B = "kitspace_Driverino-Shield"
src = "runs/e599/pick/%s/s0/work/<name>/placed.kicad_pcb (record, router/e601_fallback_launch.py DRIVERINO_SHAS)" % B
out = ["Driverino candidate layout sha256 (first 8): this job v record", "Record: " + src, "",
       "| run | candidate | file sha (full file) | log sha (search.json) | record sha | result |", "|---|---|---|---|---|---|"]
bad = 0
for run in range(3):
    d = Path("runs/e601/pick/%s/r%d" % (B, run))
    if not (d / "search.json").is_file():
        out.append("| r%d | - | - | - | - | not yet placed |" % run)
        continue
    lg = {e["setting"]: e.get("sha256", "")[:8] for e in json.load(open(d / "search.json"))["trials"]}
    for n, rs in REC.items():
        f = d / "work" / WD.get(n, n) / "placed.kicad_pcb"
        fs = hashlib.sha256(f.read_bytes()).hexdigest()[:8] if f.is_file() else "missing"
        ok = rs in (fs, lg.get(n))
        bad += not ok
        out.append("| r%d | %s | %s | %s | %s | %s |" % (run, n, fs, lg.get(n), rs, "EQUAL" if ok else "DIFF"))
out += ["", "VOID (sha clause): " + ("YES, %d DIFF" % bad if bad else "no")]
Path("runs/e601/sha_check.md").write_text("\n".join(out) + "\n")
print("diff", bad)
