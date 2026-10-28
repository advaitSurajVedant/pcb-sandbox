"""E195: score each route's finished board (what the e182 pick compared) with eval.metrics.tiers, beside the pick's key and
plain v40's scored row. Usage: e195.py <board-substring>...   Writes runs/builder/e195/<board>/<route>/row.json."""
import glob, json, os, shutil, sys
sys.path.insert(0, os.getcwd())
from eval import metrics

R = "runs/wt/e14-v54-r1/runs/eval/fr-keepout@v54-e14-c1/dev-v2-rs2"
V40 = json.load(open("runs/eval/fr-keepout@v40-e14-c1/dev-v2-rs2/summary.json"))["rows"]
OUT = "runs/builder/e195"


def brief(o):
    det = o.get("detail", {})
    errs = det.get("error_types") or {}
    rule_n = sum(n for k, n in errs.items() if k != "solder_mask_bridge") if isinstance(errs, dict) else None
    return {"T1": o.get("T1_shorts"), "T2": o.get("T2_legal_completion"), "T3": o.get("T3_drc_errors"),
            "rule_n_no_mask": rule_n, "clean": o.get("clean_pass"), "flags": o.get("flags"),
            "opens": det.get("open_connections", det.get("opens"))}


for k in sys.argv[1:]:
    d = glob.glob(R + "/*" + k + "*/s0")[0]
    bn = d.split("/")[-2]
    e = d + "/e182.json"
    info = json.load(open(e)) if os.path.exists(e) else {}
    row = {"board": bn, "pick": info.get("pick"), "keys": info.get("keys"), "elapsed_s": info.get("elapsed_s")}
    for arm in ("v40", "plan"):
        sc = f"{d}/e182_arms/{arm}/score"
        dst = f"{OUT}/{bn}/{arm}"
        os.makedirs(dst, exist_ok=True)
        for f in os.listdir(sc):
            shutil.copyfile(f"{sc}/{f}", f"{dst}/{f}")
        try:
            row[arm] = brief(metrics.tiers(f"{dst}/input.kicad_pcb", f"{dst}/routed.kicad_pcb"))
        except Exception as ex:
            row[arm] = {"err": repr(ex)[:150]}
    pv = [r for r in V40 if r["board"] == bn]
    if pv:
        t = pv[0]["tiers"]
        row["plain_v40"] = {"status": pv[0]["status"], "runtime_s": pv[0]["runtime_s"], **brief(t)}
    json.dump(row, open(f"{OUT}/{bn}/row.json", "w"))
    print(json.dumps(row)[:600])
