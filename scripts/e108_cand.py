import json
p = 'router/candidates/fr-keepout.json'
d = json.load(open(p))
d['command'][d['command'].index('--learned-vias')] = '--e108-time'
d['version'] = 52
d['note'] = ("v52 (E108): Router v40's command plus --e108-time (sets PCB_E105_FR_TIME=1 and PCB_E108_NO_REROUTE=1): "
             "Freerouting's clock = max(v40 clock, budget - elapsed - reserve); above 600 s the reroute stage is skipped "
             "and its time goes to Freerouting; fallback and pour keep their reserve. Identical to v40 at 600 s. "
             + d['note'])
json.dump(d, open(p, 'w'))
card = {"run_id": "2026-10-26-builder-fec4-v52", "role": "builder", "task": "pcb-fec4", "experiment": "E108",
        "version": "fr-keepout-v52",
        "hypothesis": "skipping the dead reroute stage above 600 s and giving its time to Freerouting leaves fewer open connections on big boards",
        "commit": "b9de51da + working tree (router/fr_keepout/__main__.py --e108-time, router/candidates/fr-keepout.json)",
        "config": {"switch": "v40 command plus --e108-time"}, "dataset": "Aleste (4956 s), karabas (1839 s)",
        "seeds": [0], "budget": {"wall_s": 4956, "gpu_h": 0}, "used": {"wall_s": 4940, "gpu_h": 0},
        "outputs": ["runs/builder/e108/summary.json"],
        "informational": {"Aleste": {"opens": 49, "shorts": 0, "clearance": 0},
                          "karabas": {"opens": 20, "shorts": 0, "clearance": 0}}}
json.dump(card, open('registry/runs/2026-10-26-builder-fec4-v52.json', 'w'))
open('registry/pending.txt', 'a').write('fr-keepout@v52\n')
