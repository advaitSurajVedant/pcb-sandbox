import json, glob, sys
sys.path.insert(0, ".")
out = []
rows = [json.loads(l) for l in open("runs/e604/argv_diff.json") if l.strip().startswith('{"row"')]
for key in ("srambo", "ExG"):
    fs = glob.glob(f"runs/eval/fr-keepout@v74-e14-q1/dev-v2-rs2/*{key}*/s0/cpu.json")
    c = json.load(open(fs[0])) if fs else {}
    cmd = c.get("cmd", [])
    out.append(f"== {key} stored cmd ({len(cmd)} items), keys: {sorted(c)[:12]}")
    for i, a in enumerate(cmd):
        out.append(f"{i:3d} {a}")
    for r in rows:
        if key.lower() in r["board"].lower():
            out.append(f"-- row {r['row']} cost {r['cost']} planes {r['planes']} env_diff {r['env_diff_vs_row1']}")
            out.append("   argv_tail " + " ".join(r["argv_tail"]))
open("runs/e604/argv_linediff.txt", "w").write("\n".join(out))
print(len(out))
