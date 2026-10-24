import json
for r in json.load(open("runs/builder/e074/plan.json")):
    if "error" in r:
        print(r["board"][:28], "ERR", r["error"][:80])
        continue
    why = {}
    for o in r["opens"]:
        k = ("ok:" if o["room"] else "NO:") + o["why"].split(" ")[0] + o["why"][-8:]
        why[k] = why.get(k, 0) + 1
    print(r["set"], r["board"][9:34].ljust(25), "conns", r["nconns"], "opens", r["n_opens"], "room", r["board_all_room"],
          "over", r["overfull_left"], "rds", r["rounds"], "s", r["seconds"], "tracks", r["tracks_in_input"], why)
