"""E453 s2: were base's passing bends still built and passing in s2 (lead-from-start on)? prints one JSON line."""
import json
R = lambda t: json.load(open(f"runs/builder/e453/{t}.json"))["rows"]


def dec(rows):
    d = {}
    for x in rows:
        if "viol" in x:
            d.setdefault((tuple(x["m"]), x["layer"], round(x["T"][0] / 1.8), round(x["T"][1] / 1.8)), []).append(x)
    return d


b, e, f = dec(R("base")), dec(R("s2")), dec(R("s2off"))
base_ok = [k for k, v in b.items() if all(y["viol"] == 0 for y in v)]
em = {}
for k, v in e.items():
    em.setdefault(k[0], []).extend(v)
kept = [k for k in base_ok if k[0] in em and any(y["viol"] == 0 for y in em[k[0]])]
lost = [k for k in base_ok if k not in [kk for kk in kept]]
bad = [(k, [(y["viol"], y["rect_hits"], y["shape_hits"]) for y in v]) for k, v in e.items() if any(y["viol"] for y in v)]
# of the s2 decisions with violations, how many are on pad vs other
padbad = [k for k, v in e.items() if any(y["shape_hits"] for y in v)]
out = dict(base_ok=len(base_ok), kept=len(kept), lost=[list(k[0]) + [k[1]] for k in lost], s2_decisions=len(e), s2_bad=len(bad),
           s2_bad_with_pad_hit=len(padbad), s2_bad_nonpad=len(bad) - len(padbad))
json.dump(out, open("runs/builder/e453/s2_cmp.json", "w"))
print(json.dumps(out)[:900])
