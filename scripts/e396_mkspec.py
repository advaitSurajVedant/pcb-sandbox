import json
c = json.load(open("router/candidates/fr-keepout.json"))
c["command"][4] = "router.fr_keepout.v64"
c["version"] = 64
c["id"] = "fr-keepout-v64"
c["note"] = ("v64 (E396): fr-keepout-v63 plus E394 trunk-end snap and staggered fan-out stubs. router.fr_keepout.v64 sets "
             "PCB_E190, PCB_E329, E329_PLAN_DIR=data/trunks, PCB_E394, PCB_E394_FANOUT itself. Single run of the "
             "fr_keepout CLI (no e182_both arms).")
json.dump(c, open("router/candidates/fr-keepout-v64.json", "w"))
print(c["command"][:6])
