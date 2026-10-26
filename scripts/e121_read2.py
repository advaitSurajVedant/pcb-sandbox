import json, subprocess, re, collections
B = "runs/builder/e077/e121run/kitspace_120-channel-test-board"
res = {}
for arm in ("arm0", "arm3"):
    d = B + "/" + arm
    r = subprocess.run(["uv", "run", "python", "tools/autopsy.py", "board", d + "/out.kicad_pcb", "--input",
                        d + "/input.kicad_pcb"], capture_output=True, text=True).stdout
    i = r.find("{")
    j = None
    try:
        j, _ = json.JSONDecoder().raw_decode(r[i:])
    except Exception:
        pass
    drc = json.load(open(d + "/drc.json"))
    viol = drc.get("violations", [])
    res[arm] = {"autopsy": {k: j[k] for k in j if k in ("opens", "classes", "vias", "designer_vias")} if j else r[:300],
                "drc_errors": len(viol), "drc_types": dict(collections.Counter(v["type"] for v in viol)),
                "unconnected": len(drc.get("unconnected_items", []))}
log = open(B + "/arm3/core.log").read().splitlines()
res["log_lines"] = len(log)
res["log_hits"] = [l[:200] for l in log if re.search(r"unlaid|reason|walls_off|bus laid|laid", l)][:15]
json.dump(res, open("runs/builder/e121/read2.json", "w"), indent=1)
print(json.dumps(res)[:2500])
