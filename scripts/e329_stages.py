import json, os
p = os.environ["TMPDIR"] + "/stages.json"
d = json.load(open(p))
for s in d:
    if s["id"] == "trunks":
        s["label"] = "Aleste's bus trunks as movable wires"
        s["does"] = ("Looks up this board's trunk plan in data/trunks (matched by a hash of its footprints) and hands its "
                     "segments to Freerouting as ordinary movable wires; boards with no plan skip this stage and run as v57.")
        s["params"] = dict(PCB_E329="1", plan_dir="data/trunks", E329_TRUNK_TYPE="normal", PCB_E190="1",
                           boards_with_plan="Aleste only")
json.dump(d, open(p, "w"))
