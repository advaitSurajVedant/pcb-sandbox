import json
dec = json.JSONDecoder()
out = []
for a in ["A-1", "A-2", "B-1", "B-2"]:
    for b in ["PSLab", "120ch"]:
        d = "runs/builder/e324/%s/%s" % (a, b)
        au = json.load(open(d + "/autopsy.json")) if False else dec.raw_decode(open(d + "/autopsy.json").read())[0]
        lg = dec.raw_decode(open(d + "/log.json").read())[0]
        rj = json.load(open(d + "/run.json"))
        row = [a + "/" + b, au["opens"], au["classes"], au["vias"].get("ours"), rj["route_s"],
               lg.get("fr_final"), lg.get("fallback"), lg.get("retry_final"), lg.get("pour"), lg.get("e190"),
               lg.get("board_rules"), lg.get("total_s")]
        out.append(row)
        print(json.dumps(row)[:420])
json.dump(out, open("runs/builder/e324/table.json", "w"))
