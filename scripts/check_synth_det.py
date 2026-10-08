"""Two-build + clean_pass check over data/boards/synth-* (pcb-rkq). Prints one JSON line."""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from eval import metrics  # noqa: E402
from eval.suites import build  # noqa: E402

bad, n = [], 0
with tempfile.TemporaryDirectory() as td:
    for d in sorted((ROOT / "data/boards").glob("synth-*")):
        n += 1
        h = [build.make_case(d / "reference.kicad_pcb", Path(td) / d.name / x) for x in ("a", "b")]
        ok = h[0]["reference_sha256"] == h[1]["reference_sha256"] and h[0]["input_sha256"] == h[1]["input_sha256"]
        t = metrics.tiers(d / "input.kicad_pcb", d / "reference.kicad_pcb")
        if not (ok and t["clean_pass"] and t["T3_drc_errors"] == 0):
            bad.append(d.name)
print(json.dumps({"checked": n, "bad": bad}))
