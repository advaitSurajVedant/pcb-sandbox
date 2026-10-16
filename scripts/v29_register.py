import json
p = "router/candidates/fr-keepout.json"
d = json.load(open(p))
d["command"] = d["command"] + ["--fr-ripup"]
d["version"] = 29
d["note"] = ("v29 (pcb-gq13): v25's command + `--fr-ripup` (default off): when a required connection is still missing at the "
             "end, rip up the <=3 least-copper other nets' tracks and vias in its box and let Freerouting re-route the region "
             "(wires kept), kept only if (shorts, required open, errors) is strictly better. Informational: kitspace_RPi_shield "
             "open 1 -> 0 clean in 2 of 2 routes; hm-mod-rpi-rtc 2 -> 1 (not clean); other 4 targets unchanged; kept 0 on "
             "the boards where it found nothing better. runs/builder/fr-keepout-v29/. Earlier: ") + d["note"]
json.dump(d, open(p, "w"), indent=1)
