"""E246 patch: spine.run -> plan_group() closure + conflict rounds behind PCB_E246_LEGAL"""
import re
p = "router/core/spine.py"
s = open(p).read()
a = s.index("    for gk, idxs in groups.items():\n        if only and str(gk) not in only.split(\",\"):\n            continue\n")
head = s[:a]
rest = s[a:]
rest = rest.replace("    for gk, idxs in groups.items():\n        if only and str(gk) not in only.split(\",\"):\n            continue\n",
  "    def plan_group(gk, idxs, bans_init=()):\n        if only and str(gk) not in only.split(\",\"):\n            return\n", 1)
rest = rest.replace("D0, bans, rep_att = D, [], []", "D0, bans, rep_att = D, list(bans_init), []", 1)
rest = rest.replace("        if pts is None:\n            continue\n        for lane_k, i in enumerate(oa):\n            w = ws[i]",
  "        if pts is None:\n            return\n        for lane_k, i in enumerate(oa):\n            w = ws[i]", 1)
rest = rest.replace("            w[\"plan\"] = cells_plan(w[\"dpts\"], src[\"grid\"], src[\"grid\"][\"layers\"])\n",
  "            w[\"plan\"] = cells_plan(w[\"dpts\"], src[\"grid\"], src[\"grid\"][\"layers\"])\n            w[\"lane_idx\"] = [len(legsA[i]) if legsA else 2, len(w[\"dpts\"]) - (len(legsB[i]) if legsB else 2)]\n", 1)
# stamping of this bus into extra
old = rest[rest.index("        for k in idxs:\n            dp = bd[k][\"dpts\"]"):rest.index("        rep.update(order_ok")]
rest = rest.replace(old, "        stamp(idxs)\n", 1)
rest = rest.replace("        report.append(rep)\n    Path(out).mkdir", "        report.append(rep)\n        reps[gk] = rep\n\n    for gk, idxs in groups.items():\n        plan_group(gk, idxs)\n    legal_rounds(groups, bd, plan_group, extra, stamp, x0, y0, nx, ny, report, reps)\n    Path(out).mkdir", 1)
stamp = '''    reps = {}

    def stamp(idxs):
        for k in idxs:
            dp = bd[k]["dpts"]
            if not dp:
                continue
'''
body = old.split("            dp = bd[k][\"dpts\"]\n",1)[1]
stamp += body + "\n"
head = head + stamp
open(p, "w").write(head + rest)
