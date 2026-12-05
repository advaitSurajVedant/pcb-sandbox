import json
R = "/home/advait/pcb-sandbox/"
c = json.load(open(R + "router/candidates/fr-keepout-v71.json"))
c["id"] = "fr-keepout-v74"
c["command"] = [x.replace("router.fr_keepout.v71", "router.fr_keepout.v74") for x in c["command"]]
c["version"] = 74
c["note"] = "v74 (E571): v73 (two arms, via cost 50 and 25, pick) + PCB_E571_HOLE_CLR=1 in both arms: the own finisher keeps each drilled hole's clearance."
json.dump(c, open(R + "router/candidates/fr-keepout-v74.json", "w"))
card = {"run_id": "2026-12-04-builder-fce51-fr-keepout-v74", "role": "builder", "task": "pcb-fce51", "experiment": "E571",
        "version": "fr-keepout-v74",
        "hypothesis": "v73 + finisher hole clearance: P8000 ends with 0 opens and 0 DRC on >=2 of 3 t runs, no board past its noise band, 0 shorts",
        "commit": "dfa3a6c0c + working tree", "config": {"switch": "PCB_E571_HOLE_CLR=1 (set by router.fr_keepout.v74 for both arms)", "parent": "fr-keepout-v73"},
        "dataset": "dev-v2 t1-t3 + q1", "seeds": [0], "budget": {"wall_s": 0, "gpu_h": 0}, "used": {"wall_s": 400, "gpu_h": 0},
        "outputs": ["router/fr_keepout/v74.py", "router/candidates/fr-keepout-v74.json", "runs/builder/e571/table.md"],
        "informational": {"replay": "own_finisher r1, 28 stored v73 boards: P8000 opens 1-2 -> 0 (3/3), all others identical, 0 new DRC"}}
json.dump(card, open(R + "registry/runs/2026-12-04-builder-fce51-fr-keepout-v74.json", "w"), indent=1)
with open(R + "registry/pending.txt", "a") as f:
    f.write("fr-keepout-v74\n")
t = open(R + "runs/builder/e571/table.md").read()
t += ("\n## Step 2 (pcb-fce51): q1 rows added; flag now env PCB_E571_HOLE_CLR (default off)\n"
      "| board / run | opens before | off | on | new DRC | paths lost |\n|---|---|---|---|---|---|\n"
      "| q1 ExG | 12 | 10 | 10 | none | 0 |\n| q1 120-channel | 11 | 11 | 11 | none | 0 |\n| q1 Balthazar | 1 | 1 | 1 | none | 0 |\n"
      "| q1 PSLab | 11 | 8 | 8 | none | 0 |\n| q1 nunchuk | 2 | 2 | 2 | none | 0 |\n| q1 poncho | 1 | 1 | 1 | none | 0 |\n| q1 pwm | 4 | 4 | 4 | none | 0 |\n"
      "Replayed: own_finisher round 1 on 28 v73 boards (t1-t3 7 each = 21, q1 = 7). The E190 last pass (router/fr_keepout/last_pass.py) does not use maze_finisher, so the flag does not touch it; not replayed.\n"
      "CALL: GO. Built fr-keepout-v74 (router/fr_keepout/v74.py).\n")
open(R + "runs/builder/e571/table.md", "w").write(t)
