"""pcb-ldt0 step 7: re-score step 6's stored routes the suite's way (rules next to routed), no rerouting."""
import json
import os
import shutil
import sys
from pathlib import Path

os.sched_setaffinity(0, set(range(0, 8)) | set(range(16, 24)))
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "runs/builder/pcb-ldt0/step6"
STORED = ROOT / "runs/eval/fr-keepout@v34-e10-r1"
RULES = ROOT / "eval/suites/rs/dev-v2-rs2"
from eval import metrics  # noqa: E402

old = {}
for l in open(OUT / "rows.jsonl"):
    r = json.loads(l)
    old[r["board"]] = r
rows = []
for bd in sorted((OUT / "boards").iterdir()):
    if not bd.is_dir():
        continue
    d = bd / "s0"
    for ext in (".kicad_pro", ".kicad_dru", ".necks.json"):
        s = d / ("input" + ext)
        if s.exists():
            shutil.copyfile(s, d / ("routed" + ext))
    rt = old[bd.name]["runtime_s"]
    t = metrics.tiers(d / "input.kicad_pcb", d / "routed.kicad_pcb", rt)
    rows.append({"board": bd.name, "seed": 0, "status": "ok", "runtime_s": rt, "tiers": t})
(OUT / "boards" / "results.jsonl").write_text("".join(json.dumps(r, default=str) + "\n" for r in rows))
from scoreboard.tools import structure_score  # noqa: E402

structure_score.main(["--run-dir", str(OUT.relative_to(ROOT) / "boards"), "--rules-dir", str(RULES.relative_to(ROOT)),
                      "--out", str(OUT.relative_to(ROOT) / "structure.json")])
st = json.loads((OUT / "structure.json").read_text())["boards"]
sres = {}
for f in STORED.rglob("results.jsonl"):
    for l in open(f):
        r = json.loads(l)
        sres[r["board"]] = r
out = []
for r in rows:
    t = r["tiers"]
    s = (st.get(r["board"]) or {}).get("ratio") or {}
    o = sres.get(r["board"], {}).get("tiers") or {}
    out.append({"board": r["board"], "clean": t.get("clean_pass"), "opens": (t.get("detail") or {}).get("unconnected_legal"),
                "T3": t.get("T3_drc_errors"), "flags": t.get("flags"), "v34_clean": o.get("clean_pass"),
                "v34_opens": (o.get("detail") or {}).get("unconnected_legal"), "v34_T3": o.get("T3_drc_errors"),
                "ratio": s})
(OUT / "rows_suite.jsonl").write_text("".join(json.dumps(r) + "\n" for r in out))
print(json.dumps({"clean_on": sum(1 for r in out if r["clean"]), "n": len(out),
                  "v34_clean": sum(1 for r in out if r["v34_clean"])}))
