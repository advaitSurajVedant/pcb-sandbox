import json, os
O = "runs/builder/e391s2"
bs = ["Nunchuk", "Aleste", "karabas-nano", "PSLab"]
L = ["| board | w | arm | lifted | start | whole | new DRC marks | pin/box/strip/outside |", "|---|---|---|---|---|---|---|---|"]
summ = []
for a in ("ident", "keep"):
    t = {"pin": 0, "box": 0, "strip": 0, "outside": 0}
    g = n = 0
    for b in bs:
        for w in range(3):
            p = f"{O}/{a}/{b}_w{w}.json"
            if not os.path.exists(p):
                L.append(f"| {b} | {w} | {a} | - | - | FAILED | - | - |")
                continue
            r = json.load(open(p))[0]
            wh = r.get("where") or {}
            for k in t:
                t[k] += wh.get(k, 0)
            nm = sum(wh.values())
            n += 1
            g += bool(r.get("whole")) and nm == 0 and not r.get("new_drc")
            L.append(f"| {b} | {w} | {a} | {r['lifted_conn']} | {r.get('start')} (kicad open {r.get('clip_open')}) | {'y' if r.get('whole') else 'n'} | {nm} | {'/'.join(str(wh.get(k, 0)) for k in t)} |")
    summ.append(f"{a}: new marks {t} (total {sum(t.values())}); whole and no new DRC: {g} of 12 ({n} ran)")
L += [""] + summ
open(f"{O}/s2.md", "w").write("\n".join(L) + "\n")
print("\n".join(summ))
