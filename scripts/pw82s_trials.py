import json
R = "runs/eval/joint-search-v5-place-v2-rs2-e10-pin34-r1/place-v2-rs2/"
rows = json.load(open("runs/builder/pcb-w82s/part1_rows.json"))
for o in sorted(rows, key=lambda o: o["total"]):
    try:
        L = json.loads(open(R + o["board"] + "/place/placer.log").read().strip().splitlines()[-1])
    except Exception as e:
        print(o["board"][:20], "nolog", repr(e)[:60]); continue
    ts = L.get("trials", [])
    same = sum(1 for t in ts if "same placement" in str(t.get("status")))
    kill = sum(1 for t in ts if t.get("killed"))
    print(o["board"][:20], o["band"][0], "opens", o["opens"], "tot", o["total"], "trials", len(ts), "same", same, "killed", kill,
          "ret", L.get("returned"), "val", L.get("value"), "sec", L.get("seconds"), "om", L.get("open_moves", {}).get("status"))
