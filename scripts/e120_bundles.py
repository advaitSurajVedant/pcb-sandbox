"""E120 D003 count: removed nets whose designer copper ran as a bundle (parallel within ~one track pitch for 2 mm or more)."""
import glob
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, ".")
sys.path.insert(0, "tools")
from router.learn.restore import env as E  # noqa: E402
import autopsy as A  # noqa: E402

OUT = Path("runs/builder/e120")
tot_nets = bund_nets = bund_groups = boards_with = 0
rows = []
for p in sorted(glob.glob(str(OUT / "boards/*.json"))):
    r = json.load(open(p))
    if r.get("picks") is None:
        continue
    raw, _ = E.paths(r["board"])
    b = A.parse_board(raw)
    removed, _, _ = E.pick_nets(b, 0.10, 1)
    rs = set(removed)
    segs = [t for t in b["tracks"] if t[6] in rs]
    pitch = (r["width"] or 0.25) + 0.2
    adj = {k: set() for k in rs}
    for i, s in enumerate(segs):
        ls = math.hypot(s[2] - s[0], s[3] - s[1])
        if ls < 0.5:
            continue
        ux, uy = (s[2] - s[0]) / ls, (s[3] - s[1]) / ls
        for t in segs[i + 1:]:
            if t[6] == s[6] or t[5] != s[5]:
                continue
            lt = math.hypot(t[2] - t[0], t[3] - t[1])
            if lt < 0.5:
                continue
            if abs(ux * (t[3] - t[1]) / lt - uy * (t[2] - t[0]) / lt) > 0.09:
                continue
            d = abs((t[0] - s[0]) * uy - (t[1] - s[1]) * ux)
            if d > 1.3 * pitch:
                continue
            a0, a1 = sorted(((t[0] - s[0]) * ux + (t[1] - s[1]) * uy, (t[2] - s[0]) * ux + (t[3] - s[1]) * uy))
            if min(ls, a1) - max(0, a0) >= 2.0:
                adj[s[6]].add(t[6])
                adj[t[6]].add(s[6])
    seen, groups = set(), []
    for k in rs:
        if k in seen or not adj[k]:
            continue
        st, comp = [k], set()
        while st:
            x = st.pop()
            if x in comp:
                continue
            comp.add(x)
            st += list(adj[x])
        seen |= comp
        groups.append(len(comp))
    tot_nets += len(rs)
    bund_nets += sum(groups)
    bund_groups += len(groups)
    boards_with += bool(groups)
    rows.append({"board": r["board"], "removed_nets": len(rs), "bundle_groups": groups})
env = json.load(open(OUT / "env.json"))
env["d003_bundles"] = {"removed_nets": tot_nets, "nets_in_bundles": bund_nets, "bundle_groups": bund_groups,
                       "boards_with_bundle": boards_with, "boards": len(rows),
                       "rule": "parallel within 1.3 pitch (width+0.2 mm), same layer, overlap >= 2 mm, groups of >= 2 nets",
                       "one_by_one_vs_together": "not run: bundle_core takes whole routed boards, not a removed-net set (see note)"}
env["d003_rows"] = rows
json.dump(env, open(OUT / "env.json", "w"), indent=1)
print(json.dumps(env["d003_bundles"]))
