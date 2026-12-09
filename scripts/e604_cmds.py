import json, glob, os
f = glob.glob("runs/eval/fr-keepout@v74-e14-q1/dev-v2-rs2/*ExG*/s0/cpu.json")[0]
c = json.load(open(f))["cmd"]
print("FLAGS", c[13:])
for l in open("runs/eval/fr-keepout@v74-e14-q1/dev-v2-rs2/results.jsonl"):
    r = json.loads(l)
    if "ExG" in r["board"]:
        ci = r.get("candidate_info") or {}
        print(json.dumps(ci.get("e565", ci))[:500])
for b in sorted(os.listdir("runs/suites/dev-v2-rs2")):
    if any(k in b for k in ("ExG", "P8000", "srambo", "tiny", "Control")):
        print(b)
