"""E115: summarize both arms on the 3 boards -> runs/builder/e115/arms.json and 6 lines."""
import collections
import json

out = {}
for arm in ("plain", "corridor"):
    for b in ("PSLab", "karabas-nano", "P8000"):
        try:
            r = json.load(open("runs/builder/e115/%s/%s.json" % (arm, b)))
            ev = json.load(open("runs/builder/e115/%s/%s.events.json" % (arm, b)))
        except OSError:
            continue
        kept = [m for m in r["moves"] if m["kept"]]
        why = collections.Counter(e.get("why", "tried")[:30] for e in ev)
        out["%s/%s" % (arm, b)] = dict(
            opens_seen=len(ev), wires_opens=r["wires_opens"], tried=r["tried"], freed=r["kept"],
            bundle_moves=sum(1 for m in kept if m["bundle_move"]), single_moves=sum(1 for m in kept if not m["bundle_move"]),
            tried_bundle=sum(1 for m in r["moves"] if m["bundle_move"]),
            new_errors=sum(sum(m["worse"].values()) for m in kept), unconn=[r["before_unconn"], r["after_unconn"]],
            partial=[r["partial_before"] and r["partial_before"]["score"], r["partial_after"] and r["partial_after"]["score"]],
            seconds=r["seconds"], why=dict(why.most_common(6)))
json.dump(out, open("runs/builder/e115/arms.json", "w"), indent=1)
for k, v in out.items():
    print(k, {x: v[x] for x in ("opens_seen", "wires_opens", "tried", "freed", "bundle_moves", "single_moves", "unconn", "partial", "seconds")})
