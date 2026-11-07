import json, re
d = "runs/builder/e403/run/p8000/"
a = json.loads(open(d + "autopsy.json").read().split("\n}\n")[0] + "\n}")
print({k: v for k, v in a.items() if not isinstance(v, (list, dict))})
print({k: (len(v) if isinstance(v, list) else v) for k, v in a.items() if isinstance(v, (list, dict))})
def s(p):
    t = [0, 0, 0]
    for l in open(p):
        m = re.search(r"ours ([\d.]+) mm, (\d+) vias \((\d+) in rows", l)
        if m: t[0] += float(m[1]); t[1] += int(m[2]); t[2] += int(m[3])
    return [round(t[0]), t[1], t[2]]
print("v63", s("runs/builder/e403/base/pcbench__P8000_WDC_Emulator_P8000_WDC_Emulator.txt"), "plan", s(d + "bundles.txt"))
