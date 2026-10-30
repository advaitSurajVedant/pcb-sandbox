import glob, json, subprocess, sys
mode = sys.argv[1]  # via | all
chains = sys.argv[2].split(",")
stems = [f.split("/")[-1][:-5] for f in sorted(glob.glob("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/*.json"))]
rows = []
for s in stems:
    d = json.load(open("runs/autopsy/fr-keepout@v40-e14-c2/dev-v2-rs2/%s.json" % s))
    if not d.get("list"):
        continue
    if mode == "via" and ("Aleste" in s or not any(o["class"] == "via" for o in d["list"])):
        continue
    for c in chains:
        r = subprocess.run(["uv", "run", "python", "scripts/e251_step3.py", s, c, mode, "runs/builder/e251/c_%s/%s/%s" % (mode, s[9:30], c)],
                           capture_output=True, text=True)
        ln = (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1]
        try:
            j = json.loads(ln)
            ln = "%s %s n=%d kept=%d opens %d->%d shorts+%d drc+%d %s %ds" % (j["board"], c, j["opens"], j["kept"], j["opens_before"], j["opens_after"], j["new_shorts"], j["new_drc"], j["new_types"], j["s"])
        except Exception:
            pass
        print(ln[:300], flush=True)
