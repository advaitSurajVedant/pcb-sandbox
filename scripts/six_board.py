"""Informational run of fr-keepout (pcb-6sx) on one case dir (input.kicad_pcb/.kicad_pro) into runs/builder/6sx/<tag>/.

    uv run python scripts/six_board.py <case_dir> <tag> [budget_s=300]     prints one JSON line (tiers + stitch/fallback)
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from eval import metrics  # noqa: E402

src, tag = Path(sys.argv[1]), sys.argv[2]
budget = sys.argv[3] if len(sys.argv) > 3 else "300"
dst = Path("runs/builder/6sx") / tag
dst.mkdir(parents=True, exist_ok=True)
for ext in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
    if (src / f"input{ext}").exists():
        shutil.copyfile(src / f"input{ext}", dst / f"input{ext}")
p = subprocess.run([sys.executable, "-m", "router.fr_keepout", str(dst / "input.kicad_pcb"),
                    str(dst / "routed.kicad_pcb"), budget, "0"], capture_output=True, text=True)
(dst / "err.txt").write_text(p.stderr)
line = [ln for ln in p.stdout.splitlines() if ln.startswith("{")][-1]
(dst / "log.json").write_text(line)
d = json.loads(line)
t = metrics.tiers(dst / "input.kicad_pcb", dst / "routed.kicad_pcb", d["total_s"])
dd = t["detail"]
st, fb = d.get("stitch", {}), d.get("fallback", {})
print(json.dumps({"tag": tag, "total_s": d["total_s"], "T0": t["T0_integrity_ok"], "T1": t["T1_shorts"],
                  "T2": t["T2_legal_completion"], "T3": t["T3_drc_errors"], "unconn": dd.get("unconnected_legal"),
                  "stitch": [st.get("added"), st.get("tried"), st.get("after")],
                  "fb": [fb.get("added"), fb.get("tried"), fb.get("stopped")]}))
