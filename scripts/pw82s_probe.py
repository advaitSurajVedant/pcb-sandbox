import json
B = "runs/eval/joint-search-v5-place-v2-rs2-e10-pin34-r1/place-v2-rs2/avr_frs_shield_avr_frs/"
d = json.load(open(B + "routed_drc.json"))
print(list(d)[:15])
for k in d:
    if "unconn" in k.lower():
        print(k, str(d[k])[:500])
p = json.load(open(B + "routed.kicad_pro"))["net_settings"]
print(str(p["netclass_assignments"])[:300], str(p["netclass_patterns"])[:300])
r = json.load(open(B + "routed.required.json"))
print(str(r["groups"])[:600], str(r["check"])[:600])
