import importlib.util, json, csv
from pathlib import Path
sp = importlib.util.spec_from_file_location("au", "tools/autopsy.py")
au = importlib.util.module_from_spec(sp); sp.loader.exec_module(au)
R = Path("runs/builder/e520/job/work"); O = Path("runs/builder/e525")
O.mkdir(parents=True, exist_ok=True)


def key(o):
    return (o["net"], tuple(sorted([tuple(o["a"]), tuple(o["b"])])))


rows = []; meta = {}
for s in (0, 1, 2):
    wd = R / ("s%d-plain" % s); bare = str(wd / "bare.kicad_pcb")
    tr = [json.loads(l) for l in (wd / "stages/trace.jsonl").read_text().splitlines()]
    j = {}
    for ln in (wd / "log.txt").read_text().splitlines():
        if ln.startswith('{"router"'):
            j = json.loads(ln)
    m = {k: j.get(k) for k in ("budget_s", "freerouting_cap_s", "job_timeout_s", "freerouting_exit", "fr_final", "total_s", "fallback_start_s", "fallback_s", "retry")}
    m["trunk_wires"] = j.get("trunks", {}).get("wires")
    m["stage_t"] = {t["stage"]: t["t_s"] for t in tr}
    m["opens_by_stage"] = {}
    per = {}
    for t in tr:
        r = au.autopsy(str(wd / "stages" / t["file"]), bare, None)
        per[t["stage"]] = {key(o): o for o in r["list"]}
        m["opens_by_stage"][t["stage"]] = [len(r["list"]), sum(1 for o in r["list"] if o["class"] == "wires")]
    meta[s] = m
    final = per[tr[-1]["stage"]]
    for k, fo in final.items():
        if fo["class"] != "wires":
            continue
        for t in tr:
            o = per[t["stage"]].get(k)
            rows.append(dict(seed=s, net=k[0], a=k[1][0], stage=t["stage"], t_s=t["t_s"], open=int(o is not None), cls=o["class"] if o else "", blockers=" ".join(o["blockers"]) if o else "", length=fo["length"]))
with open(O / "trace.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
json.dump(meta, open(O / "meta.json", "w"), indent=1)
print(len(rows), {s: meta[s]["opens_by_stage"] for s in meta})
