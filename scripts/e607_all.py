import json, pathlib, sys
from collections import Counter
sys.path.insert(0, "/home/advait/pcb-sandbox/scripts")
from e607_drc import run, R

rows = [json.loads(l) for l in open(R / "runs/e579/dev/dev_rows.jsonl")]
want = {("kitspace_PSLab", 1, "v74"), ("kitspace_PSLab", 1, "v75"), ("WDC_Emulator", 1, "v74"),
        ("nano-revB", 1, "v74"), ("bobc", 1, "v74"), ("bobc", 1, "v75")}


def errs(r):
    return [x for x in r.get("violations", []) if x.get("severity") == "error"]


def key(v):
    ps = sorted((round(i["pos"]["x"], 2), round(i["pos"]["y"], 2)) for i in v.get("items", []))
    return (v["type"], tuple(ps))


def near(k, S):
    for s in S:
        if s[0] == k[0] and len(s[1]) == len(k[1]) and all(abs(a[0] - b[0]) <= .011 and abs(a[1] - b[1]) <= .011 for a, b in zip(s[1], k[1])):
            return True
    return False


out = {}
inputs = {}
for r in rows:
    b = r["board"].split("__")[-1]
    tag0 = None
    for w in want:
        if w[0] in b and w[1] == r["run"] and w[2] == r["arm"]:
            tag0 = w
    if not tag0:
        continue
    short = tag0[0]
    if short not in inputs:
        inputs[short] = errs(run(r["input"], r["input"], f"{short}_in"))
    ro = errs(run(r["routed"], r["input"], f"{short}_{r['arm']}"))
    ikeys = [key(v) for v in inputs[short]]
    c = Counter(); ci = Counter()
    for v in ro:
        c[v["type"]] += 1
        if near(key(v), ikeys):
            ci[v["type"]] += 1
    out[f"{short}_{r['arm']}"] = {"n": len(ro), "input_n": len(inputs[short]), "types": dict(c), "in_input": dict(ci)}
    print(short, r["arm"], len(ro), "input", len(inputs[short]), dict(c), "in_input", dict(ci))
json.dump(out, open(R / "runs/e607/drc.json", "w"), indent=1)
