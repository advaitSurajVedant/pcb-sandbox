import importlib.util, json, glob, os
spec = importlib.util.spec_from_file_location("autopsy", "tools/autopsy.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
root = "runs/builder/e077/e092run"
rows = []
for b in ["kitspace_120-channel-test-board", "bobc_matrix_clock", "clock_cb2"]:
    for arm in ["arm0", "arm3"]:
        d = root + "/" + b + "/" + arm
        inp = d + "/input.kicad_pcb"
        files = [("final", d + "/out.kicad_pcb")]
        if arm == "arm3":
            files.insert(0, ("core", d + "/core.kicad_pcb"))
        if b != "clock_cb2":
            files += [(os.path.basename(f)[3:-10], f) for f in sorted(glob.glob(d + "/stages/*.kicad_pcb"))]
        for name, f in files:
            try:
                r = m.autopsy(f, inp)
                keep = {k: v for k, v in r.items() if isinstance(v, (int, float, str)) or k in ("classes",)}
                rows.append({"board": b, "arm": arm, "snap": name, "r": keep})
            except Exception as e:
                rows.append({"board": b, "arm": arm, "snap": name, "err": str(e)[:100]})
json.dump(rows, open("runs/builder/e092/read.json", "w"), indent=1)
for x in rows:
    print(x["board"][:8], x["arm"], x["snap"], x.get("r", {}).get("opens"), x.get("r", {}).get("classes"), x.get("err"))
