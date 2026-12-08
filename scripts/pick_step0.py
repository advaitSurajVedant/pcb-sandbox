import json, glob, os
R = "runs/eval/joint-search-v5-place-v2-rs2-e12-pin40-r1/place-v2-rs2/"
for b in ["ThinkerShield", "WeatherSpot", "bee-light", "fan_controller", "kitspace_Driverino", "rgb-strip"]:
    for d in glob.glob(R + b + "*"):
        try:
            j = json.loads(open(d + "/place/placer.log").read().strip().splitlines()[0])
        except Exception as e:
            print(b, "ERR", e)
            continue
        h = [j.get(k) for k in ("version", "pair", "copper_contact", "budget_s", "returned", "seconds")]
        st = [(t["setting"], t["status"][:10], t.get("value")) for t in j["trials"]]
        print(os.path.basename(d)[:14], h, st)
