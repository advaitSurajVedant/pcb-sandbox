import re
f = "router/fr_keepout/lanes.py"
L = open(f).read().split("\n")
# find block: from 'ex = ()' (after net = ...) through the 'st["drawn"] += 1' line
i0 = next(i for i, l in enumerate(L) if l == "            ex = ()")
i1 = next(i for i, l in enumerate(L) if l == '            st["drawn"] += 1')
blk = L[i0 + 2:i1 + 1]  # after 'layer = p["layer"]'
assert L[i0 + 1].strip() == 'layer = p["layer"]'
new = L[:i0 + 2]
new += ['            alts = [layer] + ([("B.Cu" if layer == "F.Cu" else "F.Cu")] if E130 else [])',
        '            done_ = False',
        '            for layer in alts:',
        '                if done_:',
        '                    break']
body = []
for l in blk:
    body.append("    " + l if l.strip() else l)
# replace continue inside the attempt loop by a retry; counters stay (per attempt)
new += body
new += ['                done_ = True']
new += ['            if done_ and E130 and layer != p["layer"]:',
        '                st["e130_other_layer"] = st.get("e130_other_layer", 0) + 1']
new += L[i1 + 1:]
s = "\n".join(new)
s = s.replace("def draw_lanes(", 'E130 = os.environ.get("PCB_E130", "0") == "1"  # E130: a ribbon that fails on its layer is tried on the other copper layer\n\n\ndef draw_lanes(', 1)
open(f, "w").write(s)
