"""E570: list stored v73 P8000 runs, their files and own_finisher/e190 info lines.
usage: python3 scripts/e570_list.py"""
import glob, os, re
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for r in ("q1", "t1", "t2", "t3"):
    ds = glob.glob(f"{R}/runs/eval/fr-keepout@v73-e14-{r}/*/*P8000*/s*")
    print(r, len(ds))
    for d in ds:
        fs = sorted(os.listdir(d))
        print(" ", d.replace(R + "/", ""), fs)
        if os.path.isdir(d + "/stages"):
            print("   stages:", sorted(os.listdir(d + "/stages")))
        for f in ("candidate.log",):
            p = os.path.join(d, f)
            if os.path.exists(p):
                for l in open(p, errors="replace"):
                    if re.search(r"own_finisher|e190|last_pass|finisher", l):
                        print("   LOG", l.strip()[:300])
