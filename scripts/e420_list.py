import json, os
R = "/home/advait/pcb-sandbox/"
P = R + "runs/autopsy/fr-keepout@v63-e14-c3/dev-v2-rs2/pcbench__"
for b in ("nunchuk_rf_hw_NunchukRF_V3", "ponchoeduciaaiot_ponchoeduciaaiot", "kitspace_PSLab"):
    d = json.load(open(P + b + ".json"))
    print(d["board"][-14:], d["runtime_s"], d["opens"], os.path.exists(R + d["routed"]),
          [(o["net"], o["class"], o["length"]) for o in d["list"]])
