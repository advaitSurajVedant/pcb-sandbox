import json
d = "/home/advait/pcb-sandbox/runs/builder/e391s2/ident/"
for w in ["Nunchuk_w1", "PSLab_w0", "PSLab_w1", "PSLab_w2", "Aleste_w2"]:
    try:
        print(w, json.load(open(d + w + "_r1.json"))[0]["win"])
    except Exception as e:
        print(w, "none", e)
