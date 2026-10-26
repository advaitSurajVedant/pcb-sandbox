import json, subprocess, glob, os
B = "runs/builder/e077/e121run/kitspace_120-channel-test-board"
out = {}
for arm in ("arm0", "arm3"):
    d = B + "/" + arm
    row = {}
    r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", d + "/out.kicad_pcb", "--input",
                        d + "/input.kicad_pcb"], capture_output=True, text=True)
    lines = r.stdout.splitlines()
    row["autopsy_head"] = lines[:8]
    row["via_cause"] = sum(1 for l in lines if l.strip().startswith("via "))
    row["free_cause"] = sum(1 for l in lines if l.strip().startswith("free "))
    row["wires_cause"] = sum(1 for l in lines if l.strip().startswith("wires "))
    row["walled_cause"] = sum(1 for l in lines if l.strip().startswith("walled "))
    try:
        row["drc"] = json.load(open(d + "/drc.json"))
    except Exception as e:
        row["drc"] = str(e)
    st = []
    for f in sorted(glob.glob(d + "/stages/*.kicad_pcb")):
        p = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "partial", f, "--input", d + "/input.kicad_pcb"],
                           capture_output=True, text=True).stdout
        try:
            j = json.loads(p.strip().splitlines()[-1])
            st.append([os.path.basename(f), j["done"], j["connections"]])
        except Exception:
            st.append([os.path.basename(f), p[-80:]])
    row["stages"] = st
    out[arm] = row
json.dump(out, open("runs/builder/e121/read.json", "w"), indent=1)
for a in out:
    o = out[a]
    print(a, o["via_cause"], o["free_cause"], o["wires_cause"], o["walled_cause"], str(o["drc"])[:250])
    print(o["autopsy_head"][:4])
    print(o["stages"])
