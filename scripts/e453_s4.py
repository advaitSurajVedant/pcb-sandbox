"""E453 s4: per-spot first passing entry shape (variants 2,1,0). usage: python3 scripts/e453_s4.py -> runs/builder/e453/s4.json + one summary line."""
import os, subprocess, json, collections
env = dict(os.environ, PCB_E453="1", PCB_E453_LEAD0="1", PCB_E453_BEST="1")
r = subprocess.run(["python3", "scripts/e453_s1.py", "karabas-nano", "s4"], env=env, capture_output=True, text=True)
d = json.load(open("runs/builder/e453/s4.json"))
key = lambda x: (tuple(x["m"]), tuple(x["T"]))
dec = collections.OrderedDict()
for x in d["rows"]:
    dec.setdefault(key(x), []).append(x)
out = collections.Counter()
hit2 = []
for k, v in dec.items():
    ok = [x for x in v if x.get("viol") == 0]
    out["decisions"] += 1
    if ok:
        out["ok_v%s" % ok[0]["var"]] += 1
        if ok[0].get("shape_hits"):
            out["taken_with_shape_hit"] += 1
    else:
        out["plain"] += 1
        if any(x.get("shape_hits") for x in v):
            out["plain_with_padhit_attempt"] += 1
    first = v[0]
    if first.get("shape_hits"):
        hit2.append(dict(pass_later=[x["var"] for x in ok][:1]))
out["v2_padhit_decisions"] = len(hit2)
out["v2_padhit_then_pass"] = sum(1 for h in hit2 if h["pass_later"])
out["nobend_attempts"] = sum(1 for x in d["rows"] if x.get("nobend"))
# base's passing decisions
b = json.load(open("runs/builder/e453/base.json"))
bd = collections.OrderedDict()
for x in b["rows"]:
    bd.setdefault(key(x), []).append(x)
bok = [k for k, v in bd.items() if v and all(y.get("viol") == 0 for y in v if "viol" in y) and any("viol" in y for y in v)]
out["base_ok_decisions"] = len(bok)
out["base_ok_kept"] = sum(1 for k in bok if k in dec and any(x.get("viol") == 0 for x in dec[k]))
out["why"] = d["summary"].get("e453_why")
json.dump(dict(out), open("runs/builder/e453/s4_table.json", "w"))
print(json.dumps(dict(out)), r.stderr[-200:])
