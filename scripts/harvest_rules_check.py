"""pcb-ivc verify: run build_boardset.process() on one board, refill then no refill, like do_repo().
usage: harvest_rules_check.py <clone_dir_name> <relpath>   (prints one JSON line; outputs runs/builder/harvest-rules/)
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))
import build_boardset as bb  # noqa: E402

bb.OUT = ROOT / "runs" / "builder" / "harvest-rules" / "boards"
bb.OUT.mkdir(parents=True, exist_ok=True)
name, rel = sys.argv[1], sys.argv[2]
repo = ROOT / "runs" / "tmp" / "clones" / name
owner, rn = name.split("__", 1)
p = repo / rel
short = hashlib.sha1(rel.encode()).hexdigest()[:6]
bid = f"{owner}__{rn}__{bb.slug(p)}"[:70] + "__" + short
meta = {"license": bb.repo_license(repo) or "unknown", "family": f"github:{owner}/{rn}",
        "source_url": f"https://github.com/{owner}/{rn}"}
res = {"id": bid}
for tag, extra in (("refill", {"refill": True}), ("norefill", {})):
    process = bb.process
    process.last_tiers = None
    row, why = process(p, bid, dict(meta, orig=p, **extra))
    t = process.last_tiers or {}
    res[tag] = {"accepted": bool(row), "why": why, "rules_source": process.last_rules.get(".kicad_pro"),
                "T1": t.get("T1_shorts"), "T2": t.get("T2_legal_completion"), "T3": t.get("T3_drc_errors")}
out = ROOT / "runs" / "builder" / "harvest-rules" / (bid + ".json")
out.write_text(json.dumps(res, indent=1))
print(json.dumps(res))
