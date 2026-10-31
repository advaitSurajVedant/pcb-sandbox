import json, glob, os
R = "runs/eval/own-finisher@v1-e14-c1/dev-v2-rs2/"
for f in sorted(glob.glob("runs/autopsy/own-finisher@v1-e14-c1/dev-v2-rs2/pcbench__*.json")):
    d = json.load(open(f))
    po = [o for o in d["list"] if o.get("power")]
    if not po:
        continue
    b = os.path.basename(f)[:-5]
    nets = {}
    for o in po:
        k = (o["net"], o["class"]); nets[k] = nets.get(k, 0) + 1
    line = ""
    try:
        for l in open(R + b + "/s0/candidate.log"):
            if l.startswith("power-pour"):
                line = l.strip()[:170]
    except Exception as e:
        line = str(e)
    print(b[8:30], nets, "|", line)
