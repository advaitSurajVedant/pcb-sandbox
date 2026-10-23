"""Part 1a: scorer row vs own kicad-cli drc check on 6 stored Hort outputs (+ input).
Writes runs/builder/fr-keepout-v43/check.json; prints <=12 lines."""
import glob, json, subprocess, time, collections
from pathlib import Path
O = Path("runs/builder/fr-keepout-v43")
O.mkdir(parents=True, exist_ok=True)


def drc(pcb, tag):
    pcb = Path(pcb)
    out = O / ("drc-%s.json" % tag)
    t = time.time()
    subprocess.run(["tools/kicad-cli", "pcb", "drc", "--format", "json", "--severity-all",
                    "--all-track-errors", "-o", str(out), str(pcb)], capture_output=True)
    d = json.load(open(out))
    v = collections.Counter(x["type"] for x in d["violations"])
    return {"s": round(time.time() - t, 1), "unconn": len(d.get("unconnected_items", [])), "viol": dict(v)}


res = {}
for v in ("v37-e10", "v40-e11"):
    for r in (1, 2, 3):
        pat = "runs/eval/fr-keepout@%s-r%d/dev-v2-rs2/pcbench__Horticulture*/s0" % (v, r)
        S = Path(glob.glob(pat)[0])
        row = [json.loads(l) for l in open(S.parent.parent / "results.jsonl") if "Horticulture" in l][0]
        t = row["tiers"]
        key = "%sr%d" % (v[:3], r)
        res[key] = {"score": [t["clean_pass"], t["detail"]["unconnected_legal"], t["T3_drc_errors"]],
                    "own": drc(S / "routed.kicad_pcb", key)}
        if v == "v37-e10" and r == 1:
            res["input"] = {"own": drc(S / "input.kicad_pcb", "input")}
json.dump(res, open(O / "check.json", "w"), indent=1)
inp = res["input"]["own"]["viol"]
for k, x in res.items():
    o = x["own"]
    ex = {a: b - inp.get(a, 0) for a, b in o["viol"].items() if b - inp.get(a, 0)} if k != "input" else {}
    print(k, x.get("score"), "unconn", o["unconn"], "extra", ex, o["s"], "s")
