import json, os, sys
R = "runs/builder/e138/run"
for d in ["T-karabas", "T-PSLab", "T-120ch", "U-karabas", "U-PSLab", "A-karabas", "A-PSLab"]:
    p = os.path.join(R, d)
    print("==", d, sorted(os.listdir(p))[:12] if os.path.isdir(p) else "missing")
    for f in ("partial.txt", "autopsy.txt"):
        fp = os.path.join(p, f)
        if os.path.exists(fp):
            print(f, open(fp).read()[:500].replace("\n", " | "))
    ip = os.path.join(p, "info.json")
    if os.path.exists(ip):
        j = json.load(open(ip))
        print("info keys", list(j)[:25])
