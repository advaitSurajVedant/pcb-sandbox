import glob, json
for k in ["Balthazar", "NunchukRF", "ponchoedu", "pwm-2420"]:
    f = glob.glob(f"runs/eval/fr-keepout@v40-e13-c3/dev-v2-rs2/*{k}*/s0/candidate.log")[0]
    print("==", k)
    n = 0
    for l in open(f):
        try:
            d = json.loads(l)
        except Exception:
            if any(w in l for w in ("fallback", "elapsed", "open", "final", "wall")):
                print(l.strip()[:200])
            continue
        sel = dict((x, d[x]) for x in d if any(w in x for w in ("elapsed", "wall", "budget", "fallback", "open", "total")))
        print(str(sel)[:300])
