"""Stage view for Horticulture (v37 vs v40) from stored logs. Prints <=20 lines per call; arg = 'log' | 'work'."""
import os, sys, hashlib
base = "runs/eval"
H = "dev-v2-rs2/pcbench__Horticulture_Light_EQ_3-Band_3_channel_led_driver_rev0.4/s0"
mode = sys.argv[1] if len(sys.argv) > 1 else "log"
for v in ("v37-e10", "v40-e11"):
    for r in (1, 2, 3):
        d = f"{base}/fr-keepout@{v}-r{r}/{H}"
        if mode == "log":
            for l in open(d + "/candidate.log"):
                print(f"{v[:3]}r{r}", l.strip()[:230])
        else:
            w = d + "/fr-work"
            for f in sorted(os.listdir(w))[:8]:
                p = os.path.join(w, f)
                if os.path.isfile(p):
                    print(f"{v[:3]}r{r}", f, os.path.getsize(p), hashlib.sha256(open(p, "rb").read()).hexdigest()[:10])
