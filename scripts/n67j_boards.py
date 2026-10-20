import json
rows = {}
for r in (1, 2, 3):
    for l in open(f"runs/eval/fr-keepout@v34-e9-r{r}/dev-v2-rs/results.jsonl"):
        x = json.loads(l)
        rows.setdefault(x["board"], []).append(x)
unc, cl = [], []
for b, xs in rows.items():
    n = open(f"runs/eval/fr-keepout@v34-e9-r1/dev-v2-rs/{b}/s0/input.kicad_pcb").read().count("(pad ")
    (cl if all(x["tiers"]["clean_pass"] for x in xs) else unc).append((b, n, [int(x["tiers"]["clean_pass"]) for x in xs]))
print(len(unc), len(cl))
for u in sorted(unc, key=lambda u: -u[1]): print(u)
print("clean large:")
for c in sorted(cl, key=lambda u: -u[1])[:8]: print(c)
