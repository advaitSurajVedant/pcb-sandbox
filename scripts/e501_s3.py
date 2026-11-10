"""E501 s3 pre-check: score finished boards (s2 final.kicad_pcb) with eval.metrics.tiers, build synthetic summaries.
usage: e501_s3.py tiers cN   -> runs/builder/e501/s3/cN_tiers.json (resumable)
       e501_s3.py build cN   -> A.json (v63 rows with finished tiers swapped in), B.json (stored)"""
import sys, json, shutil, copy
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
mode, c = sys.argv[1], sys.argv[2]
EV = ROOT / f"runs/eval/fr-keepout@v63-e14-{c}/dev-v2-rs2"
W = ROOT / "runs/builder/e501/s3"
W.mkdir(parents=True, exist_ok=True)
S = json.load(open(EV / "summary.json"))
fin = {}
for l in open(ROOT / f"runs/builder/e501/s2/{c}/results.jsonl"):
    d = json.loads(l)
    p = ROOT / f"runs/builder/e501/s2/{c}" / d["board"][-30:] / "final.kicad_pcb"
    if p.exists():
        fin[d["board"]] = p
out = W / f"{c}_tiers.json"
if mode == "tiers":
    from eval import metrics, run_suite
    from eval import rs_cases
    from eval.suites import build
    cases = {x["id"]: x for x in rs_cases.cases(ROOT / "eval/suites/rs/dev-v2-rs2/dev-v2-rs2.json", W / "cases")}
    res = json.load(open(out)) if out.exists() else {}
    for r in S["rows"]:
        b = r["board"]
        full = next((k for k in fin if k == b), None)
        if full is None or b in res:
            continue
        src = Path(cases[b]["input"])
        o = W / f"{c}_{b[-25:]}.kicad_pcb"
        shutil.copyfile(fin[full], o)
        for ext in (".kicad_pro", ".kicad_dru"):
            if src.with_suffix(ext).exists():
                shutil.copyfile(src.with_suffix(ext), o.with_suffix(ext))
        t = metrics.tiers(src, o, runtime_s=r["tiers"].get("T5_runtime_s"), reference=cases[b].get("reference"))
        t["detail"] = {}
        res[b] = t
        json.dump(res, open(out, "w"))
else:
    res = json.load(open(out))
    A = copy.deepcopy(S)
    for r in A["rows"]:
        if r["board"] in res:
            r["tiers"] = res[r["board"]]
    A["meta"]["candidate"] = f"v63+finisher-v2-{c}"
    json.dump(A, open(W / f"{c}_A.json", "w"))
    json.dump(S, open(W / f"{c}_B.json", "w"))
    rows = []
    for r in S["rows"]:
        if r["board"] in res:
            a, b = res[r["board"]], r["tiers"]
            rows.append((r["board"][-22:], b["T2_legal_completion"], a["T2_legal_completion"], b["T1_shorts"], a["T1_shorts"],
                         b["T3_drc_errors"], a["T3_drc_errors"], b["T5_vias"], a["T5_vias"]))
    json.dump(rows, open(W / f"{c}_rows.json", "w"))
    for x in rows:
        print(x)
