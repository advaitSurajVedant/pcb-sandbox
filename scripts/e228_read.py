import json, subprocess, os
R = "runs/builder/e204"
out = {}
for b in ["kitspace_PSLab", "kitspace_120-channel-test-board"]:
    for a in ["model", "random", "oracle"]:
        d = f"{R}/{b}-{a}"
        if a == "model":
            d = f"{R}/e228use/{b}-model"
        if not os.path.exists(d + "/routed.kicad_pcb"):
            continue
        p = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", d + "/routed.kicad_pcb",
                            "--input", d + "/input.kicad_pcb"], capture_output=True, text=True)
        try:
            j = json.loads(p.stdout)
        except Exception:
            out[d] = p.stdout[-300:] + p.stderr[-200:]
            continue
        s = {k: v for k, v in j.items() if not isinstance(v, (list, dict))}
        for k in ("causes", "by_cause", "counts"):
            if k in j:
                s[k] = j[k]
        try:
            dr = json.load(open(d + "/drc.json"))
            s["drc"] = {k: v for k, v in dr.items() if not isinstance(v, (list, dict))} if isinstance(dr, dict) else len(dr)
        except Exception as e:
            s["drc"] = str(e)
        out[d] = s
json.dump(out, open("runs/builder/e228/use/read.json", "w"), indent=1)
for k, v in out.items():
    print(k.split("/")[-1], json.dumps(v)[:400])
