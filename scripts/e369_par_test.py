"""E369 s5: parallel vs serial best-of-4 on 2 small boards. Out runs/builder/e369/par/rows.jsonl"""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from router import e360_lay  # noqa: F401
from router import e338_lay_search as m
OUT = ROOT / "runs/builder/e369/par"
OUT.mkdir(parents=True, exist_ok=True)
B = ["headstage-adapter_headstage_adapter"]
for par in "01":
    m.ARMS["P" + par] = dict(m.ARMS["SW1T"], PCB_PLAN_BEST_OF="4", PCB_PLAN_KEEP="1", PCB_PLAN_PICK="sbs", PCB_PLAN_PAR=par)
m.OUT = OUT
for b in B:
    for par in "01":
        r = m.one((b, "P" + par, 900))
        wd = OUT / "work" / b / ("P" + par)
        try:
            pp = json.loads((wd / "lay.json").read_text().strip().splitlines()[-1])["plan_pick"]
        except Exception as e:
            pp = {"err": str(e)[:60]}
        row = dict(board=b, par=par, status=r.get("status"), kept=r.get("kept_mm"), secs=r.get("secs"), pick=pp.get("pick"), scores=pp.get("scores"), vsecs=pp.get("secs"))
        print(json.dumps(row))
        open(OUT / "rows.jsonl", "a").write(json.dumps(row) + "\n")
