import json
for k in ["Aleste_w1", "Nunchuk_w0", "PSLab_w1"]:
    r = json.load(open(f"runs/builder/e401/own/{k}.json"))[0]
    print(k, {x: r.get(x) for x in ("lifted_conn", "start", "pins", "clip_open", "left_open", "dangling", "new_drc", "where", "secs")})
