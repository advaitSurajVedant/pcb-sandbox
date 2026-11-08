import sys, importlib.util, json
spec = importlib.util.spec_from_file_location("ap", "tools/autopsy.py"); ap = importlib.util.module_from_spec(spec); sys.modules["ap"] = ap; spec.loader.exec_module(ap)
R = sys.argv[1]
r = ap.bundles_only(R + "/input.kicad_pcb")
SETS = {("J5", "RN5"), ("J6", "U2"), ("RN5", "U6"), ("J5", "U6"), ("U1", "U2")}
n = 0
for b in r["list"]:
    if (b["a"], b["b"]) in SETS:
        n += 1
        print({k: (v if k != "nets" else len(v)) for k, v in b.items()})
print(n, list(r["list"][0].keys()))
