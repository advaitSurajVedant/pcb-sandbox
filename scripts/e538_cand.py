import json
d = json.load(open("router/candidates/fr-keepout-v70.json"))
d["id"] = "fr-keepout-v71"
d["command"] = [c.replace("v70", "v71") for c in d["command"]]
d["version"] = 71
d["note"] = "v71 (E538): v70 + own finisher (r1+r4) last, static 2% time share (20-120 s) off the budget. router.fr_keepout.v71 sets the env (v70's plus PCB_OWN_FINISHER, PCB_FINISHER_R4, PCB_FIN_STATIC)."
json.dump(d, open("router/candidates/fr-keepout-v71.json", "w"))
