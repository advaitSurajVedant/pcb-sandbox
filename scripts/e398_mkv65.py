import json
c = json.load(open("router/candidates/fr-keepout-v64.json"))
c["command"][4] = "router.fr_keepout.v65"
c["version"] = 65
c["id"] = "fr-keepout-v65"
c["note"] = ("v65 (E398): fr-keepout-v64 plus the trunk cut: most-crossed planned trunk runs (share per board in "
             "data/e398_cut.json) go back to Freerouting as plain nets. router.fr_keepout.v65 sets PCB_E398_CUT then v64's switches.")
json.dump(c, open("router/candidates/fr-keepout-v65.json", "w"))
s = json.load(open("/tmp/claude-1000/stages.json"))
for x in s:
    if x["id"] == "trunks":
        x["params"]["PCB_E398_CUT"] = "data/e398_cut.json"
        x["params"]["entry"] = "router.fr_keepout.v65 (v64 switches + trunk cut)"
        x["does"] += " Then the most-crossed runs per board (10% Aleste, 30% karabas-nano) are dropped from the plan and left to Freerouting."
json.dump(s, open("/tmp/claude-1000/stages65.json", "w"))
