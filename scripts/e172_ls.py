import glob, os
runs = ["e13-c1", "e13-c2", "e13-c3", "e11-r1", "e11-r2", "e11-r3"]
keys = ["Balthazar", "NunchukRF", "ponchoedu", "pwm-2420"]
for r in runs:
    for k in keys:
        g = glob.glob(f"runs/eval/fr-keepout@v40-{r}/dev-v2-rs2/*{k}*")
        for p in g[:1]:
            files = []
            for root, _, fs in os.walk(p):
                for f in fs:
                    files.append(os.path.relpath(os.path.join(root, f), p))
            print(r, k, len(files), sorted(files)[:14] if r == "e13-c3" else "")
