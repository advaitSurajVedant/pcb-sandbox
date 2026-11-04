import json
dec = json.JSONDecoder()
def short(v):
    if isinstance(v, dict):
        return {k: (x if not isinstance(x, (list, dict)) else "<%s>" % type(x).__name__) for k, x in v.items()}
    return v
for a in ["A-1", "B-1", "B-2"]:
    for b in ["PSLab", "120ch"]:
        lg = dec.raw_decode(open("runs/builder/e324/%s/%s/log.json" % (a, b)).read())[0]
        print(a, b, "retry", short(lg.get("retry")), "rf", short(lg.get("retry_final")), "pour", short(lg.get("pour")), "e190", short(lg.get("e190")), "stages", len(__import__("os").listdir("runs/builder/e324/%s/%s/stages" % (a, b))))
